! Diagnósticos escalares dos casos físicos (microetapa 10.12).
!
! Tradução de measure em experiments/solver/comum/kelvin_helmholtz_common.py,
! usada a cada passo pelos casos de Kelvin-Helmholtz e de dipolos. Cada grandeza
! é avaliada na localização própria do campo: u e v nas faces, divergência nos
! centros, vorticidade nos vértices e o módulo da velocidade nos centros, com
!   u_c = (u(i) + u(i+1))/2,  v_c = (v(j) + v(j+1))/2.
! As médias usam a soma pairwise do NumPy (reductions_mod).
module case_diagnostics_mod
    use, intrinsic :: ieee_exceptions, only: ieee_status_type
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    use grid_mod, only: grid_type
    use operators_mod, only: divergence, vorticity, OPERATORS_OK
    use reductions_mod, only: numpy_mean
    use navier_stokes_mod, only: ns_state, begin_raise_region, end_raise_region
    implicit none
    private

    !> Códigos de stat.
    integer, parameter, public :: MEASURE_OK = 0
    integer, parameter, public :: MEASURE_ERR_FIELD = 1     ! forma ou valores de u, v
    integer, parameter, public :: MEASURE_ERR_NONFINITE = 2 ! diagnóstico não finito

    !> Grandezas de measure, na ordem do dicionário Python.
    integer, parameter, public :: MEASURE_N = 13
    integer, parameter, public :: M_STEP = 1, M_TIME = 2, M_DT = 3, M_CFL = 4, &
        M_DIV_MAX = 5, M_DIV_L2 = 6, M_U_MAX = 7, M_V_MAX = 8, M_VELOCITY_MAX = 9, &
        M_KINETIC_ENERGY = 10, M_ENSTROPHY = 11, M_U_MEAN = 12, M_V_MEAN = 13

    public :: measure

contains

    !> Calcula os 13 diagnósticos de measure para o estado hidrodinâmico.
    subroutine measure(estado, grid, dt, data, stat)
        type(ns_state), intent(in) :: estado
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt
        real(dp), intent(out) :: data(MEASURE_N)
        integer, intent(out) :: stat
        real(dp), allocatable :: div(:, :), omega(:, :)
        type(ieee_status_type) :: saved
        real(dp) :: u_max, v_max, u_center, v_center, velocity_max
        integer :: i, j, stat_div, stat_omega
        logical :: raised

        data = 0.0_dp
        allocate(div(grid%nx, grid%ny), omega(grid%nx, grid%ny))
        call divergence(estado%u, estado%v, grid, div, stat_div)
        call vorticity(estado%u, estado%v, grid, omega, stat_omega)
        stat = MEASURE_ERR_FIELD
        if (stat_div /= OPERATORS_OK .or. stat_omega /= OPERATORS_OK) return

        ! O NumPy só avisa em overflow; a falha vem do teste de finitude ao
        ! final, como no Python. A região IEEE evita a interrupção do Debug.
        call begin_raise_region(saved)
        u_max = maxval(abs(estado%u))
        v_max = maxval(abs(estado%v))
        velocity_max = 0.0_dp
        do j = 1, grid%ny
            do i = 1, grid%nx
                u_center = 0.5_dp * (estado%u(i, j) + estado%u(grid%ip_x(i), j))
                v_center = 0.5_dp * (estado%v(i, j) + estado%v(i, grid%ip_y(j)))
                velocity_max = max(velocity_max, hypot(u_center, v_center))
            end do
        end do
        data(M_STEP) = real(estado%iteracao, dp)
        data(M_TIME) = estado%tempo
        data(M_DT) = dt
        data(M_CFL) = dt * (u_max / grid%dx + v_max / grid%dy)
        data(M_DIV_MAX) = maxval(abs(div))
        data(M_DIV_L2) = sqrt(numpy_mean(div**2))
        data(M_U_MAX) = u_max
        data(M_V_MAX) = v_max
        data(M_VELOCITY_MAX) = velocity_max
        data(M_KINETIC_ENERGY) = 0.5_dp * numpy_mean(estado%u**2 + estado%v**2)
        data(M_ENSTROPHY) = 0.5_dp * numpy_mean(omega**2)
        data(M_U_MEAN) = numpy_mean(estado%u)
        data(M_V_MEAN) = numpy_mean(estado%v)
        call end_raise_region(saved, raised)
        stat = MEASURE_ERR_NONFINITE
        if (.not. all(ieee_is_finite(data))) return
        stat = MEASURE_OK
    end subroutine measure

end module case_diagnostics_mod
