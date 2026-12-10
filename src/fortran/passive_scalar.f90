! Transporte conservativo do escalar passivo na malha escalonada (microetapa 10.12).
!
! Tradução de src/python/passive_scalar.py. O escalar chi fica nos centros; os
! fluxos usam a média de chi nas faces e as velocidades normais das faces:
!   H = (u_e chi_e - u_w chi_w)/dx + (v_n chi_n - v_s chi_s)/dy,
!   chi_e = (chi(i) + chi(i+1))/2,  u_e = u(i+1),  u_w = u(i)  (idem em y).
! O avanço usa AB2 na convecção e Crank-Nicolson/ADI com kappa = 1/Pe:
!   rhs = dt (-H_AB2 + L_h chi / Pe),  chi_novo = chi + solve_adi(rhs).
! Os blocos np.errstate(..., "raise") do Python são regiões IEEE de
! navier_stokes_mod (begin_raise_region/end_raise_region).
module passive_scalar_mod
    use, intrinsic :: ieee_exceptions, only: ieee_status_type
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    use grid_mod, only: grid_type
    use operators_mod, only: laplacian, check_scalar_field, OPERATORS_OK
    use reductions_mod, only: numpy_sum, numpy_mean
    use time_integration_mod, only: adams_bashforth, AB2_OK
    use adi_mod, only: adi_type, prepare_adi, solve_adi, adi_matches, ADI_OK
    use projection_mod, only: positive_scalar
    use navier_stokes_mod, only: begin_raise_region, end_raise_region
    implicit none
    private

    !> Códigos de stat (correspondem aos erros de passive_scalar.py).
    integer, parameter, public :: SCALAR_OK = 0
    integer, parameter, public :: SCALAR_ERR_PARAMETER = 1  ! dt ou Pe inválidos
    integer, parameter, public :: SCALAR_ERR_FIELD = 2      ! forma ou valores dos campos
    integer, parameter, public :: SCALAR_ERR_PREPARED = 3   ! ADI incompatível com malha, dt ou Pe
    integer, parameter, public :: SCALAR_ERR_OVERFLOW = 4   ! exceção IEEE ou valor não finito

    !> Diagnósticos de scalar_diagnostics, na ordem do dicionário Python.
    integer, parameter, public :: SCALAR_N_DIAGNOSTICS = 7
    integer, parameter, public :: CHI_MASS = 1, CHI_MEAN = 2, CHI_VARIANCE = 3, &
        CHI_MINIMUM = 4, CHI_MAXIMUM = 5, CHI_BELOW_INITIAL = 6, CHI_ABOVE_INITIAL = 7

    !> Estado do Python: chi, H_current, H_previous (None => has_previous falso) e step.
    type, public :: scalar_state
        real(dp), allocatable :: chi(:, :), h_current(:, :), h_previous(:, :)
        logical :: has_previous = .false.
        integer :: step = 0
    end type scalar_state

    public :: convective_flux, prepare_passive_scalar, initial_scalar_state, &
              advance_scalar, scalar_diagnostics

contains

    !> Divergência dos fluxos de chi nas faces u e v, na posição de chi.
    subroutine convective_flux(chi, u, v, grid, h, stat)
        real(dp), intent(in) :: chi(:, :), u(:, :), v(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(out) :: h(:, :)
        integer, intent(out) :: stat
        type(ieee_status_type) :: saved
        real(dp) :: chi_e, chi_w, chi_n, chi_s
        integer :: i, j, stat_field
        logical :: raised

        call check_scalar_field(chi, grid, stat_field)
        if (stat_field == OPERATORS_OK) call check_scalar_field(u, grid, stat_field)
        if (stat_field == OPERATORS_OK) call check_scalar_field(v, grid, stat_field)
        stat = SCALAR_ERR_FIELD
        if (stat_field /= OPERATORS_OK) return
        if (any(shape(h) /= shape(chi))) return

        call begin_raise_region(saved)
        do j = 1, grid%ny
            do i = 1, grid%nx
                chi_e = 0.5_dp * (chi(i, j) + chi(grid%ip_x(i), j))
                chi_w = 0.5_dp * (chi(i, j) + chi(grid%im_x(i), j))
                chi_n = 0.5_dp * (chi(i, j) + chi(i, grid%ip_y(j)))
                chi_s = 0.5_dp * (chi(i, j) + chi(i, grid%im_y(j)))
                h(i, j) = (u(grid%ip_x(i), j) * chi_e - u(i, j) * chi_w) / grid%dx &
                          + (v(i, grid%ip_y(j)) * chi_n - v(i, j) * chi_s) / grid%dy
            end do
        end do
        call end_raise_region(saved, raised)
        stat = SCALAR_ERR_OVERFLOW
        if (raised) return
        if (.not. all(ieee_is_finite(h))) return
        stat = SCALAR_OK
    end subroutine convective_flux

    !> Prepara o ADI periódico para difusividade kappa = 1/Pe.
    subroutine prepare_passive_scalar(grid, dt, pe, prepared, stat)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt, pe
        type(adi_type), intent(out) :: prepared
        integer, intent(out) :: stat
        real(dp) :: kappa
        integer :: stat_inner
        logical :: valid

        stat = SCALAR_ERR_PARAMETER
        call inverse_peclet(dt, pe, kappa, valid)
        if (.not. valid) return
        call prepare_adi(grid, dt, kappa, prepared, stat_inner)
        if (stat_inner /= ADI_OK) return
        stat = SCALAR_OK
    end subroutine prepare_passive_scalar

    !> Guarda chi e seu fluxo no instante inicial, sem histórico.
    subroutine initial_scalar_state(chi, u, v, grid, state, stat)
        real(dp), intent(in) :: chi(:, :), u(:, :), v(:, :)
        type(grid_type), intent(in) :: grid
        type(scalar_state), intent(out) :: state
        integer, intent(out) :: stat

        stat = SCALAR_ERR_FIELD
        if (size(chi, 1) /= grid%nx .or. size(chi, 2) /= grid%ny) return
        allocate(state%chi, source=chi)
        allocate(state%h_current(grid%nx, grid%ny))
        call convective_flux(chi, u, v, grid, state%h_current, stat)
        state%has_previous = .false.
        state%step = 0
    end subroutine initial_scalar_state

    !> Avança chi com AB2 na convecção e Crank-Nicolson/ADI na difusão.
    !> O fluxo novo usa as velocidades já projetadas; o estado de entrada não muda.
    subroutine advance_scalar(state, u_new, v_new, grid, dt, pe, prepared, novo, stat)
        type(scalar_state), intent(in) :: state
        real(dp), intent(in) :: u_new(:, :), v_new(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt, pe
        type(adi_type), intent(in) :: prepared
        type(scalar_state), intent(out) :: novo
        integer, intent(out) :: stat
        real(dp), allocatable :: h_ab2(:, :), lap(:, :), rhs(:, :), delta(:, :)
        type(ieee_status_type) :: saved
        real(dp) :: kappa
        integer :: nx, ny, stat_inner
        logical :: valid, raised

        stat = SCALAR_ERR_PARAMETER
        call inverse_peclet(dt, pe, kappa, valid)
        if (.not. valid) return
        stat = SCALAR_ERR_PREPARED
        if (.not. adi_matches(prepared, grid, dt, kappa)) return
        stat = SCALAR_ERR_FIELD
        call check_scalar_field(state%chi, grid, stat_inner)
        if (stat_inner == OPERATORS_OK) call check_scalar_field(state%h_current, grid, stat_inner)
        if (stat_inner == OPERATORS_OK .and. state%has_previous) &
            call check_scalar_field(state%h_previous, grid, stat_inner)
        if (stat_inner /= OPERATORS_OK) return

        nx = grid%nx
        ny = grid%ny
        allocate(h_ab2(nx, ny), lap(nx, ny), rhs(nx, ny), delta(nx, ny), novo%chi(nx, ny), &
                 novo%h_current(nx, ny))
        stat = SCALAR_ERR_OVERFLOW
        call begin_raise_region(saved)
        if (state%has_previous) then
            call adams_bashforth(state%h_current, h_ab2, stat_inner, state%h_previous)
        else
            call adams_bashforth(state%h_current, h_ab2, stat_inner)
        end if
        if (stat_inner == AB2_OK) then
            call laplacian(state%chi, grid, lap, stat_inner)
            if (stat_inner == OPERATORS_OK) then
                rhs = dt * (-h_ab2 + lap / pe)
                call solve_adi(rhs, prepared, delta, stat_inner)
                if (stat_inner == ADI_OK) novo%chi = state%chi + delta
            end if
        end if
        call end_raise_region(saved, raised)
        ! AB2_OK, OPERATORS_OK e ADI_OK valem zero.
        if (raised .or. stat_inner /= 0) return
        if (.not. all(ieee_is_finite(novo%chi))) return

        call convective_flux(novo%chi, u_new, v_new, grid, novo%h_current, stat)
        if (stat /= SCALAR_OK) return
        allocate(novo%h_previous, source=state%h_current)
        novo%has_previous = .true.
        novo%step = state%step + 1
    end subroutine advance_scalar

    !> Massa, média, variância, extremos e violações da faixa inicial (lower, upper).
    !> Sem initial_range, a faixa é a do próprio campo e as violações são nulas.
    subroutine scalar_diagnostics(chi, grid, diag, stat, initial_range)
        real(dp), intent(in) :: chi(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(out) :: diag(SCALAR_N_DIAGNOSTICS)
        integer, intent(out) :: stat
        real(dp), intent(in), optional :: initial_range(2)
        real(dp) :: mean, lower, upper, minimum, maximum

        diag = 0.0_dp
        call check_scalar_field(chi, grid, stat)
        if (stat /= OPERATORS_OK) then
            stat = SCALAR_ERR_FIELD
            return
        end if
        mean = numpy_mean(chi)
        minimum = minval(chi)
        maximum = maxval(chi)
        lower = minimum
        upper = maximum
        if (present(initial_range)) then
            lower = initial_range(1)
            upper = initial_range(2)
        end if
        ! np.sum(chi) * dx * dy é avaliado da esquerda para a direita.
        diag(CHI_MASS) = (numpy_sum(chi) * grid%dx) * grid%dy
        diag(CHI_MEAN) = mean
        diag(CHI_VARIANCE) = numpy_mean((chi - mean)**2)
        diag(CHI_MINIMUM) = minimum
        diag(CHI_MAXIMUM) = maximum
        diag(CHI_BELOW_INITIAL) = max(0.0_dp, lower - minimum)
        diag(CHI_ABOVE_INITIAL) = max(0.0_dp, maximum - upper)
        stat = SCALAR_OK
    end subroutine scalar_diagnostics

    !> Valida dt e Pe (escalares positivos e finitos) e calcula kappa = 1/Pe.
    !> Pe subnormal faz 1/Pe exceder a faixa; isso também invalida os parâmetros.
    subroutine inverse_peclet(dt, pe, kappa, valid)
        real(dp), intent(in) :: dt, pe
        real(dp), intent(out) :: kappa
        logical, intent(out) :: valid
        type(ieee_status_type) :: saved
        logical :: raised

        kappa = 0.0_dp
        valid = positive_scalar(dt) .and. positive_scalar(pe)
        if (.not. valid) return
        call begin_raise_region(saved)
        kappa = 1.0_dp / pe
        call end_raise_region(saved, raised)
        valid = .not. raised
    end subroutine inverse_peclet

end module passive_scalar_mod
