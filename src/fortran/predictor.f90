! Preditor incremental de velocidades: AB2, Crank-Nicolson e ADI (microetapa 10.10).
!
! Tradução de src/python/predictor.py (Danaila et al., 2006, cap. 12, eqs.
! 12.9 e 12.33-12.36), passos A e B do Algoritmo 12.1, com p no instante atual:
!   rhs_u = dt (-G_h^x p + H_AB2(Hu) + L_h u / Re),  u* = u + solve_adi(rhs_u),
!   rhs_v = dt (-G_h^y p + H_AB2(Hv) + L_h v / Re),  v* = v + solve_adi(rhs_v),
! com o ADI preparado para kappa = 1/Re e compartilhado pelos dois incrementos.
! Os termos convectivos atuais (Hu, Hv) são devolvidos para o próximo passo.
module predictor_mod
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    use grid_mod, only: grid_type
    use operators_mod, only: laplacian, pressure_gradient, OPERATORS_OK
    use convection_mod, only: convective_terms, CONVECTION_OK
    use time_integration_mod, only: adams_bashforth, AB2_OK
    use adi_mod, only: adi_type, prepare_adi, solve_adi, adi_matches, ADI_OK
    implicit none
    private

    !> Códigos de stat (correspondem aos erros de predictor.py).
    integer, parameter, public :: PREDICTOR_OK = 0
    integer, parameter, public :: PREDICTOR_ERR_HISTORY = 1    ! só um dos históricos presente
    integer, parameter, public :: PREDICTOR_ERR_PARAMETER = 2  ! dt ou Re inválidos
    integer, parameter, public :: PREDICTOR_ERR_FIELD = 3      ! forma ou valores dos campos
    integer, parameter, public :: PREDICTOR_ERR_PREPARED = 4   ! ADI incompatível
    integer, parameter, public :: PREDICTOR_ERR_OVERFLOW = 5   ! resultado não finito

    public :: predictor

contains

    !> Retorna u_star, v_star, hu e hv. Os históricos são ambos presentes ou ausentes.
    subroutine predictor(u, v, p, grid, dt, re, u_star, v_star, hu, hv, stat, &
                         hu_anterior, hv_anterior, prepared)
        real(dp), intent(in) :: u(:, :), v(:, :), p(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt, re
        real(dp), intent(out) :: u_star(:, :), v_star(:, :), hu(:, :), hv(:, :)
        integer, intent(out) :: stat
        real(dp), intent(in), optional :: hu_anterior(:, :), hv_anterior(:, :)
        type(adi_type), intent(in), optional, target :: prepared
        type(adi_type), target :: local_adi
        type(adi_type), pointer :: adi
        real(dp), allocatable :: hu_ab2(:, :), hv_ab2(:, :), gx(:, :), gy(:, :)
        real(dp), allocatable :: lap(:, :), rhs(:, :), delta(:, :)
        real(dp) :: kappa
        integer :: nx, ny, stat_inner

        if (present(hu_anterior) .neqv. present(hv_anterior)) then
            stat = PREDICTOR_ERR_HISTORY
            return
        end if
        stat = PREDICTOR_ERR_PARAMETER
        if (.not. (ieee_is_finite(dt) .and. ieee_is_finite(re))) return
        if (.not. (dt > 0.0_dp .and. re > 0.0_dp)) return

        nx = grid%nx
        ny = grid%ny
        allocate(hu_ab2(nx, ny), hv_ab2(nx, ny), gx(nx, ny), gy(nx, ny), lap(nx, ny), &
                 rhs(nx, ny), delta(nx, ny))
        stat = PREDICTOR_ERR_FIELD
        if (any(shape(u_star) /= shape(u)) .or. any(shape(v_star) /= shape(u)) &
            .or. any(shape(hu) /= shape(u)) .or. any(shape(hv) /= shape(u))) return
        call convective_terms(u, v, grid, hu, hv, stat_inner)
        if (stat_inner /= CONVECTION_OK) return
        if (present(hu_anterior)) then
            call adams_bashforth(hu, hu_ab2, stat_inner, hu_anterior)
            if (stat_inner == AB2_OK) call adams_bashforth(hv, hv_ab2, stat_inner, hv_anterior)
        else
            call adams_bashforth(hu, hu_ab2, stat_inner)
            if (stat_inner == AB2_OK) call adams_bashforth(hv, hv_ab2, stat_inner)
        end if
        if (stat_inner /= AB2_OK) return

        kappa = 1.0_dp / re
        if (present(prepared)) then
            if (.not. adi_matches(prepared, grid, dt, kappa)) then
                stat = PREDICTOR_ERR_PREPARED
                return
            end if
            adi => prepared
        else
            call prepare_adi(grid, dt, kappa, local_adi, stat_inner)
            if (stat_inner /= ADI_OK) then
                stat = PREDICTOR_ERR_PARAMETER
                return
            end if
            adi => local_adi
        end if

        stat = PREDICTOR_ERR_FIELD
        call pressure_gradient(p, grid, gx, gy, stat_inner)
        if (stat_inner /= OPERATORS_OK) return
        stat = PREDICTOR_ERR_OVERFLOW
        call laplacian(u, grid, lap, stat_inner)
        if (stat_inner /= OPERATORS_OK) return
        rhs = dt * (-gx + hu_ab2 + lap / re)
        call solve_adi(rhs, adi, delta, stat_inner)
        if (stat_inner /= ADI_OK) return
        u_star = u + delta

        call laplacian(v, grid, lap, stat_inner)
        if (stat_inner /= OPERATORS_OK) return
        rhs = dt * (-gy + hv_ab2 + lap / re)
        call solve_adi(rhs, adi, delta, stat_inner)
        if (stat_inner /= ADI_OK) return
        v_star = v + delta
        if (all(ieee_is_finite(u_star)) .and. all(ieee_is_finite(v_star))) stat = PREDICTOR_OK
    end subroutine predictor

end module predictor_mod
