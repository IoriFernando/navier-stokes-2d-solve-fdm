! Euler explícito para du/dt = L_h u + fonte em malha periódica (microetapa 10.6).
!
! Tradução de src/python/heat_explicit.py (Danaila et al., 2006, cap. 12,
! Exercício 12.2). O limite de estabilidade difusivo é
!   dt <= cfl / [2 (1/dx^2 + 1/dy^2)],  0 < cfl <= 1,
! calculado, como no Python, fatorando pelo menor espaçamento para não formar
! dx**2 ou dy**2 isoladamente. O passo é u^(n+1) = u^n + dt (L_h u^n + fonte).
module heat_explicit_mod
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    use grid_mod, only: grid_type
    use operators_mod, only: laplacian, OPERATORS_OK
    implicit none
    private

    !> Códigos de stat (correspondem aos erros de heat_explicit.py).
    integer, parameter, public :: HEAT_OK = 0
    integer, parameter, public :: HEAT_ERR_DIMENSION = 1   ! forma diferente de (nx, ny)
    integer, parameter, public :: HEAT_ERR_NONFINITE = 2   ! campo ou fonte não finitos
    integer, parameter, public :: HEAT_ERR_PARAMETER = 3   ! cfl, dt ou espaçamento inválidos
    integer, parameter, public :: HEAT_ERR_OVERFLOW = 4    ! resultado não finito

    public :: stable_time_step, heat_step

contains

    !> dt = cfl / [2(1/dx² + 1/dy²)], com 0 < cfl <= 1.
    subroutine stable_time_step(grid, cfl, dt, stat)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: cfl
        real(dp), intent(out) :: dt
        integer, intent(out) :: stat
        real(dp) :: small, large, ratio

        dt = 0.0_dp
        stat = HEAT_ERR_PARAMETER
        if (.not. ieee_is_finite(cfl)) return
        if (.not. (cfl > 0.0_dp .and. cfl <= 1.0_dp)) return
        if (.not. (ieee_is_finite(grid%dx) .and. ieee_is_finite(grid%dy))) return
        if (.not. (grid%dx > 0.0_dp .and. grid%dy > 0.0_dp)) return
        small = min(grid%dx, grid%dy)
        large = max(grid%dx, grid%dy)
        ! Fatorar pelo menor espaçamento evita formar dx**2 ou dy**2 isoladamente.
        ratio = small / large
        dt = (cfl * small / (2 * (1 + ratio * ratio))) * small
        if (ieee_is_finite(dt) .and. dt > 0.0_dp) stat = HEAT_OK
    end subroutine stable_time_step

    !> u_next = u + dt * (L_h u + source), com dt positivo e estável.
    subroutine heat_step(u, source, grid, dt, u_next, stat)
        real(dp), intent(in) :: u(:, :), source(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt
        real(dp), intent(out) :: u_next(:, :)
        integer, intent(out) :: stat
        real(dp), allocatable :: lap(:, :)
        real(dp) :: dt_max
        integer :: stat_field

        call check_pair(u, source, grid, stat)
        if (stat /= HEAT_OK) return
        if (any(shape(u_next) /= shape(u))) then
            stat = HEAT_ERR_DIMENSION
            return
        end if
        ! Um passo acima do limite pode amplificar modos da malha.
        call stable_time_step(grid, 1.0_dp, dt_max, stat)
        if (stat /= HEAT_OK) return
        stat = HEAT_ERR_PARAMETER
        if (.not. ieee_is_finite(dt)) return
        if (.not. (dt > 0.0_dp .and. dt <= dt_max)) return

        allocate(lap(grid%nx, grid%ny))
        call laplacian(u, grid, lap, stat_field)
        if (stat_field /= OPERATORS_OK) then
            stat = HEAT_ERR_OVERFLOW
            return
        end if
        ! A expressão inteira usa u^n; u_next é um array novo.
        u_next = u + dt * (lap + source)
        stat = HEAT_OK
        if (.not. all(ieee_is_finite(u_next))) stat = HEAT_ERR_OVERFLOW
    end subroutine heat_step

    !> Forma (nx, ny) e finitude do campo e da fonte, na ordem do Python.
    subroutine check_pair(u, source, grid, stat)
        real(dp), intent(in) :: u(:, :), source(:, :)
        type(grid_type), intent(in) :: grid
        integer, intent(out) :: stat

        stat = HEAT_OK
        if (grid%nx < 3 .or. size(u, 1) /= grid%nx .or. size(u, 2) /= grid%ny &
            .or. any(shape(source) /= shape(u))) then
            stat = HEAT_ERR_DIMENSION
        else if (.not. (all(ieee_is_finite(u)) .and. all(ieee_is_finite(source)))) then
            stat = HEAT_ERR_NONFINITE
        end if
    end subroutine check_pair

end module heat_explicit_mod
