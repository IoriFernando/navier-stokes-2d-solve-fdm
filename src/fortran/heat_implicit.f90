! Avanço implícito da equação do calor em malha periódica (microetapa 10.7).
!
! Tradução de src/python/heat_implicit.py (Danaila et al., 2006, cap. 12,
! Exercício 12.3). Formulação incremental de Crank-Nicolson fatorada em ADI
! (problema de Helmholtz em cada passo):
!   rhs = dt (fonte + kappa L_h u^n),  A_x A_y delta_u = rhs,  u^(n+1) = u^n + delta_u.
! solve_heat repete o passo até a norma do incremento
!   epsilon = || sqrt(dx) sqrt(dy) (u^(n+1) - u^n) ||_2
! ficar abaixo de tol (e, opcionalmente, o resíduo estacionário abaixo de
! residual_tol) ou até max_iter passos.
module heat_implicit_mod
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    use grid_mod, only: grid_type
    use operators_mod, only: laplacian, OPERATORS_OK
    use adi_mod, only: adi_type, prepare_adi, solve_adi, adi_matches, ADI_OK
    implicit none
    private

    !> Códigos de stat (correspondem aos erros de heat_implicit.py).
    integer, parameter, public :: IMPLICIT_OK = 0
    integer, parameter, public :: IMPLICIT_ERR_DIMENSION = 1   ! forma diferente de (nx, ny)
    integer, parameter, public :: IMPLICIT_ERR_NONFINITE = 2   ! campo ou fonte não finitos
    integer, parameter, public :: IMPLICIT_ERR_PARAMETER = 3   ! dt, kappa, tol ou max_iter inválidos
    integer, parameter, public :: IMPLICIT_ERR_PREPARED = 4    ! preparação incompatível
    integer, parameter, public :: IMPLICIT_ERR_OVERFLOW = 5    ! resultado não finito

    !> Equivalente ao dicionário retornado por solve_heat.
    type, public :: heat_result
        real(dp), allocatable :: u(:, :)
        integer :: iterations = 0
        real(dp) :: epsilon = 0.0_dp
        real(dp), allocatable :: epsilon_history(:)
        real(dp) :: stationary_residual = 0.0_dp
        character(len=9) :: stop_reason = ''
    end type heat_result

    public :: heat_step, solve_heat

contains

    !> u_next = u + solve_adi(dt * (fonte + kappa L_h u)), com a preparação de prepare_adi.
    subroutine heat_step(u, source, grid, dt, prepared, kappa, u_next, stat)
        real(dp), intent(in) :: u(:, :), source(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt, kappa
        type(adi_type), intent(in) :: prepared
        real(dp), intent(out) :: u_next(:, :)
        integer, intent(out) :: stat
        real(dp), allocatable :: rhs(:, :), delta(:, :)
        integer :: stat_inner

        call check_pair(u, source, grid, stat)
        if (stat /= IMPLICIT_OK) return
        if (any(shape(u_next) /= shape(u))) then
            stat = IMPLICIT_ERR_DIMENSION
            return
        end if
        stat = IMPLICIT_ERR_PARAMETER
        if (.not. (ieee_is_finite(dt) .and. ieee_is_finite(kappa))) return
        if (.not. (dt > 0.0_dp .and. kappa >= 0.0_dp)) return
        if (.not. adi_matches(prepared, grid, dt, kappa)) then
            stat = IMPLICIT_ERR_PREPARED
            return
        end if

        allocate(rhs(grid%nx, grid%ny), delta(grid%nx, grid%ny))
        call heat_residual(u, source, grid, kappa, rhs, stat_inner)
        stat = IMPLICIT_ERR_OVERFLOW
        if (stat_inner /= OPERATORS_OK) return
        rhs = dt * rhs
        if (.not. all(ieee_is_finite(rhs))) return
        call solve_adi(rhs, prepared, delta, stat_inner)
        if (stat_inner /= ADI_OK) return
        u_next = u + delta
        if (all(ieee_is_finite(u_next))) stat = IMPLICIT_OK
    end subroutine heat_step

    !> fonte + kappa L_h u; com kappa = 0, só a fonte (como _heat_residual).
    subroutine heat_residual(u, source, grid, kappa, residual, stat)
        real(dp), intent(in) :: u(:, :), source(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: kappa
        real(dp), intent(out) :: residual(:, :)
        integer, intent(out) :: stat

        stat = OPERATORS_OK
        if (.not. (kappa > 0.0_dp)) then
            residual = source
            return
        end if
        call laplacian(u, grid, residual, stat)
        if (stat /= OPERATORS_OK) return
        residual = source + kappa * residual
    end subroutine heat_residual

    !> max |fonte + kappa L_h u|.
    real(dp) function residual_infinity(u, source, grid, kappa)
        real(dp), intent(in) :: u(:, :), source(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: kappa
        real(dp), allocatable :: residual(:, :)
        integer :: stat

        allocate(residual(grid%nx, grid%ny))
        call heat_residual(u, source, grid, kappa, residual, stat)
        residual_infinity = maxval(abs(residual))
    end function residual_infinity

    !> Avança até a tolerância ou o limite de passos; uma única preparação ADI.
    subroutine solve_heat(u, source, grid, dt, tol, max_iter, kappa, result, stat, residual_tol)
        real(dp), intent(in) :: u(:, :), source(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt, tol, kappa
        integer, intent(in) :: max_iter
        type(heat_result), intent(out) :: result
        integer, intent(out) :: stat
        real(dp), intent(in), optional :: residual_tol
        type(adi_type) :: prepared
        real(dp), allocatable :: current(:, :), next(:, :), history(:)
        real(dp) :: cell_weight, epsilon
        integer :: iteration, i, j
        logical :: converged

        stat = IMPLICIT_ERR_PARAMETER
        if (.not. ieee_is_finite(tol)) return
        if (.not. tol > 0.0_dp .or. max_iter < 1) return
        if (present(residual_tol)) then
            if (.not. ieee_is_finite(residual_tol)) return
            if (.not. residual_tol > 0.0_dp) return
        end if
        call prepare_adi(grid, dt, kappa, prepared, stat)
        if (stat /= ADI_OK) then
            stat = IMPLICIT_ERR_PARAMETER
            return
        end if

        cell_weight = sqrt(grid%dx) * sqrt(grid%dy)
        current = u
        allocate(next(grid%nx, grid%ny), history(max_iter))
        result%stop_reason = 'max_iter'
        do iteration = 1, max_iter
            call heat_step(current, source, grid, dt, prepared, kappa, next, stat)
            if (stat /= IMPLICIT_OK) return
            ! hypot.reduce sobre ravel (ordem C: j varia mais rápido), sequencial.
            ! A redução evita elevar ao quadrado incrementos muito pequenos.
            epsilon = 0.0_dp
            do i = 1, grid%nx
                do j = 1, grid%ny
                    epsilon = hypot(epsilon, cell_weight * (next(i, j) - current(i, j)))
                end do
            end do
            history(iteration) = epsilon
            current = next
            converged = epsilon < tol
            if (converged .and. present(residual_tol)) &
                converged = residual_infinity(current, source, grid, kappa) <= residual_tol
            if (converged) then
                result%stop_reason = 'tolerance'
                exit
            end if
        end do
        iteration = min(iteration, max_iter)

        result%u = current
        result%iterations = iteration
        result%epsilon = epsilon
        result%epsilon_history = history(1:iteration)
        result%stationary_residual = residual_infinity(current, source, grid, kappa)
        stat = IMPLICIT_OK
    end subroutine solve_heat

    !> Forma (nx, ny) e finitude do campo e da fonte.
    subroutine check_pair(u, source, grid, stat)
        real(dp), intent(in) :: u(:, :), source(:, :)
        type(grid_type), intent(in) :: grid
        integer, intent(out) :: stat

        stat = IMPLICIT_OK
        if (grid%nx < 3 .or. size(u, 1) /= grid%nx .or. size(u, 2) /= grid%ny &
            .or. any(shape(source) /= shape(u))) then
            stat = IMPLICIT_ERR_DIMENSION
        else if (.not. (all(ieee_is_finite(u)) .and. all(ieee_is_finite(source)))) then
            stat = IMPLICIT_ERR_NONFINITE
        end if
    end subroutine check_pair

end module heat_implicit_mod
