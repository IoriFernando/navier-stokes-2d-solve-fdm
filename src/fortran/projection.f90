! Projeção de velocidades na malha escalonada periódica (microetapa 10.9).
!
! Tradução de src/python/projection.py: passos C, D e E do Algoritmo 12.1 de
! Danaila et al. (2006, cap. 12), com o Poisson por FFT2 (10.8):
!   C: L_h phi = D_h(u*, v*) / dt                          (12.44, 12.49)
!   D: u = u* - dt G_h^x phi,  v = v* - dt G_h^y phi       (12.53, 12.54)
!   E: p_new = p + phi - dt/(2 Re) L_h phi                 (12.55)
! A soma das diferenças periódicas de D_h é zero. Se a média do RHS exceder o
! limite relativo do Poisson (64 eps) mas couber no arredondamento esperado
! da divergência, ela é subtraída, como em _projection_rhs.
module projection_mod
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    use grid_mod, only: grid_type
    use operators_mod, only: divergence, laplacian, pressure_gradient, check_scalar_field, &
                             OPERATORS_OK
    use reductions_mod, only: numpy_mean
    use poisson_fft_mod, only: poisson_fft_type, solve_poisson_fft, POISSON_OK, &
                               POISSON_ERR_INCOMPATIBLE
    implicit none
    private

    !> Códigos de stat (correspondem aos erros de projection.py).
    integer, parameter, public :: PROJECTION_OK = 0
    integer, parameter, public :: PROJECTION_ERR_DIMENSION = 1     ! forma diferente de (nx, ny)
    integer, parameter, public :: PROJECTION_ERR_NONFINITE = 2     ! campo não finito
    integer, parameter, public :: PROJECTION_ERR_PARAMETER = 3     ! dt ou Re inválidos
    integer, parameter, public :: PROJECTION_ERR_PREPARED = 4      ! Poisson de outra malha
    integer, parameter, public :: PROJECTION_ERR_INCOMPATIBLE = 5  ! média do RHS incompatível
    integer, parameter, public :: PROJECTION_ERR_POISSON = 6       ! outra falha do Poisson
    integer, parameter, public :: PROJECTION_ERR_OVERFLOW = 7      ! resultado não finito

    public :: project_velocity, projection_rhs, positive_scalar

contains

    !> Equivalente a _positive_scalar: real positivo e finito.
    logical function positive_scalar(value)
        real(dp), intent(in) :: value

        positive_scalar = ieee_is_finite(value)
        if (positive_scalar) positive_scalar = value > 0.0_dp
    end function positive_scalar

    !> RHS = D_h(u*, v*)/dt, com a média ajustada dentro do arredondamento.
    subroutine projection_rhs(u_star, v_star, grid, dt, rhs, stat)
        real(dp), intent(in) :: u_star(:, :), v_star(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt
        real(dp), intent(out) :: rhs(:, :)
        integer, intent(out) :: stat
        real(dp), parameter :: ROUNDOFF = 64 * epsilon(1.0_dp)
        real(dp) :: scale, mean_scaled, mean, bound

        call divergence(u_star, v_star, grid, rhs, stat)
        if (stat /= OPERATORS_OK) return
        rhs = rhs / dt
        scale = maxval(abs(rhs))
        if (.not. scale > 0.0_dp) return
        mean_scaled = numpy_mean(rhs / scale)
        if (abs(mean_scaled) > ROUNDOFF) then
            ! A soma das diferenças periódicas é zero. Para um campo quase
            ! solenoidal, o arredondamento da média depende da escala das velocidades.
            mean = mean_scaled * scale
            bound = maxval(abs(u_star)) * (ROUNDOFF / grid%dx) &
                    + maxval(abs(v_star)) * (ROUNDOFF / grid%dy)
            if (abs(mean) * dt <= bound) rhs = rhs - mean
        end if
    end subroutine projection_rhs

    !> Retorna u_new, v_new, p_new e phi; as entradas são preservadas.
    !! O Poisson é preparado uma vez por malha pelo chamador.
    subroutine project_velocity(u_star, v_star, p, grid, dt, re, prepared, &
                                u_new, v_new, p_new, phi, stat)
        real(dp), intent(in) :: u_star(:, :), v_star(:, :), p(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt, re
        type(poisson_fft_type), intent(in) :: prepared
        real(dp), intent(out) :: u_new(:, :), v_new(:, :), p_new(:, :), phi(:, :)
        integer, intent(out) :: stat
        real(dp), allocatable :: rhs(:, :), gx(:, :), gy(:, :), lap_phi(:, :)
        real(dp) :: pressure_factor
        integer :: stat_inner, nx, ny

        if (.not. (positive_scalar(dt) .and. positive_scalar(re))) then
            stat = PROJECTION_ERR_PARAMETER
            return
        end if
        nx = grid%nx
        ny = grid%ny
        if (prepared%nx /= nx .or. prepared%ny /= ny .or. prepared%nx == 0 &
            .or. prepared%dx < grid%dx .or. prepared%dx > grid%dx &
            .or. prepared%dy < grid%dy .or. prepared%dy > grid%dy) then
            stat = PROJECTION_ERR_PREPARED
            return
        end if
        stat = PROJECTION_ERR_DIMENSION
        if (any(shape(v_star) /= shape(u_star)) .or. any(shape(u_new) /= shape(u_star)) &
            .or. any(shape(v_new) /= shape(u_star)) .or. any(shape(p_new) /= shape(u_star)) &
            .or. any(shape(phi) /= shape(u_star))) return
        call check_scalar_field(u_star, grid, stat_inner)
        if (stat_inner == OPERATORS_OK) call check_scalar_field(v_star, grid, stat_inner)
        if (stat_inner == OPERATORS_OK) call check_scalar_field(p, grid, stat_inner)
        if (stat_inner /= OPERATORS_OK) then
            stat = PROJECTION_ERR_DIMENSION
            if (stat_inner == 2) stat = PROJECTION_ERR_NONFINITE
            return
        end if

        allocate(rhs(nx, ny), gx(nx, ny), gy(nx, ny), lap_phi(nx, ny))
        stat = PROJECTION_ERR_OVERFLOW
        call projection_rhs(u_star, v_star, grid, dt, rhs, stat_inner)
        if (stat_inner /= OPERATORS_OK) return
        if (.not. all(ieee_is_finite(rhs))) return
        call solve_poisson_fft(rhs, prepared, phi, stat_inner)
        if (stat_inner /= POISSON_OK) then
            stat = PROJECTION_ERR_POISSON
            if (stat_inner == POISSON_ERR_INCOMPATIBLE) stat = PROJECTION_ERR_INCOMPATIBLE
            return
        end if
        call pressure_gradient(phi, grid, gx, gy, stat_inner)
        if (stat_inner /= OPERATORS_OK) return
        u_new = u_star - dt * gx
        v_new = v_star - dt * gy

        call laplacian(phi, grid, lap_phi, stat_inner)
        if (stat_inner /= OPERATORS_OK) return
        ! Evita estouro em 2*re para re grande e preserva dt subnormal.
        if (re <= 1.0_dp) then
            pressure_factor = dt / (2.0_dp * re)
        else
            pressure_factor = 0.5_dp * (dt / re)
        end if
        p_new = p + phi - pressure_factor * lap_phi
        if (all(ieee_is_finite(u_new)) .and. all(ieee_is_finite(v_new)) &
            .and. all(ieee_is_finite(p_new))) stat = PROJECTION_OK
    end subroutine project_velocity

end module projection_mod
