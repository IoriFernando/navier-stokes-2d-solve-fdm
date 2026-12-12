! Condições iniciais de Kelvin-Helmholtz e de dipolos na malha escalonada
! (microetapa 10.14).
!
! Tradução de src/python/initial_conditions.py (eqs. 12.62-12.66 de Danaila et
! al., cap. 12, e projeção inicial). As expressões seguem a mesma associação
! das operações do NumPy:
!   perfil do jato:  (U0/2) (1 + tanh((Pj/2) (1 - |Ly/2 - y| / Rj)))
!   perturbação:     Ax sin(2 pi x / lambda_x)
!   u* = (1 + perturbação(x)) perfil(y) nas faces de u, v* = 0
!   psi = psi0 exp(-r^2 / lv^2), u = -2 (y - yv) / lv^2 psi, v = 2 (x - xv) / lv^2 psi
!   lv = 0,4 sqrt(2) min(xv, yv, Lx - xv, Ly - yv)
! A projeção inicial resolve L_h phi = D(u*, v*) por FFT2 e subtrai grad phi.
! Os blocos np.errstate(..., "raise") usam as regiões IEEE de navier_stokes_mod.
module initial_conditions_mod
    use, intrinsic :: ieee_exceptions, only: ieee_status_type
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    use grid_mod, only: grid_type
    use operators_mod, only: divergence, pressure_gradient, check_scalar_field, OPERATORS_OK
    use poisson_fft_mod, only: poisson_fft_type, solve_poisson_fft, POISSON_OK
    use navier_stokes_mod, only: begin_raise_region, end_raise_region
    implicit none
    private

    !> Códigos de stat (correspondem aos ValueError e FloatingPointError do Python).
    integer, parameter, public :: IC_OK = 0
    integer, parameter, public :: IC_ERR_PARAMETER = 1   ! parâmetro inválido (sinal, finitude, caso)
    integer, parameter, public :: IC_ERR_GRID = 2        ! malha ou domínio incompatível
    integer, parameter, public :: IC_ERR_FIELD = 3       ! forma ou valores dos campos
    integer, parameter, public :: IC_ERR_OVERFLOW = 4    ! exceção IEEE ou valor não finito
    integer, parameter, public :: IC_ERR_POISSON = 5     ! falha da projeção por Poisson

    real(dp), parameter :: PI = acos(-1.0_dp)

    !> Vórtice gaussiano: o dicionário {"psi0", "xv", "yv"} do Python.
    type, public :: vortex_type
        real(dp) :: psi0 = 0.0_dp, xv = 0.0_dp, yv = 0.0_dp
    end type vortex_type

    public :: jet_profile, jet_perturbation, kelvin_helmholtz, kelvin_helmholtz_scalar, &
              vortex_dipole_scalar, vortex_length, vortex_streamfunction, vortex_velocity, &
              superpose_vortices, vortex_dipole, project_initial_velocity

contains

    logical function finite_positive(value)
        real(dp), intent(in) :: value

        ! Testes aninhados: o Fortran não garante curto-circuito, e comparar NaN
        ! com > interromperia o perfil Debug (-ffpe-trap=invalid).
        finite_positive = .false.
        if (ieee_is_finite(value)) finite_positive = value > 0.0_dp
    end function finite_positive

    !> Perfil médio transversal do jato (eq. 12.63).
    subroutine jet_profile(y, ly, u0, pj, rj, profile, stat)
        real(dp), intent(in) :: y(:), ly, u0, pj, rj
        real(dp), intent(out) :: profile(:)
        integer, intent(out) :: stat
        type(ieee_status_type) :: saved
        logical :: raised

        stat = IC_OK
        if (.not. (finite_positive(ly) .and. finite_positive(u0) .and. finite_positive(pj) &
                   .and. finite_positive(rj)) .or. .not. all(ieee_is_finite(y))) then
            stat = IC_ERR_PARAMETER
            return
        end if
        if (size(profile) /= size(y)) then
            stat = IC_ERR_FIELD
            return
        end if
        call begin_raise_region(saved)
        profile = (u0 / 2.0_dp) * (1.0_dp + tanh((pj / 2.0_dp) * (1.0_dp - abs(ly / 2.0_dp - y) / rj)))
        call end_raise_region(saved, raised)
        if (raised .or. .not. all(ieee_is_finite(profile))) stat = IC_ERR_OVERFLOW
    end subroutine jet_profile

    !> Perturbação senoidal adimensional (eq. 12.64).
    subroutine jet_perturbation(x, ax, lambda_x, perturbation, stat)
        real(dp), intent(in) :: x(:), ax, lambda_x
        real(dp), intent(out) :: perturbation(:)
        integer, intent(out) :: stat
        type(ieee_status_type) :: saved
        logical :: raised

        stat = IC_OK
        if (.not. (ieee_is_finite(ax) .and. finite_positive(lambda_x)) .or. .not. all(ieee_is_finite(x))) then
            stat = IC_ERR_PARAMETER
            return
        end if
        if (size(perturbation) /= size(x)) then
            stat = IC_ERR_FIELD
            return
        end if
        call begin_raise_region(saved)
        perturbation = ax * sin(2.0_dp * PI * x / lambda_x)
        call end_raise_region(saved, raised)
        if (raised .or. .not. all(ieee_is_finite(perturbation))) stat = IC_ERR_OVERFLOW
    end subroutine jet_perturbation

    !> u* e v* originais nas faces escalonadas, sem pontos duplicados.
    subroutine kelvin_helmholtz(grid, u0, pj, rj, ax, lambda_x, u, v, stat)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: u0, pj, rj, ax, lambda_x
        real(dp), intent(out) :: u(:, :), v(:, :)
        integer, intent(out) :: stat
        real(dp) :: u1(grid%ny), u2(grid%nx), periods
        type(ieee_status_type) :: saved
        logical :: raised
        integer :: i, j

        if (.not. finite_positive(lambda_x)) then
            stat = IC_ERR_PARAMETER
            return
        end if
        ! np.isclose(periods, rint(periods), rtol=1e-12, atol=0).
        periods = grid%lx / lambda_x
        if (.not. ieee_is_finite(periods)) then
            stat = IC_ERR_PARAMETER
            return
        end if
        if (abs(periods - anint(periods)) > 1.0e-12_dp * abs(anint(periods))) then
            stat = IC_ERR_PARAMETER
            return
        end if
        if (any(shape(u) /= [grid%nx, grid%ny]) .or. any(shape(v) /= [grid%nx, grid%ny])) then
            stat = IC_ERR_FIELD
            return
        end if
        call jet_profile(grid%y_secondary, grid%ly, u0, pj, rj, u1, stat)
        if (stat /= IC_OK) return
        call jet_perturbation(grid%x_primary, ax, lambda_x, u2, stat)
        if (stat /= IC_OK) return
        call begin_raise_region(saved)
        do j = 1, grid%ny
            do i = 1, grid%nx
                u(i, j) = (1.0_dp + u2(i)) * u1(j)
            end do
        end do
        call end_raise_region(saved, raised)
        if (raised .or. .not. all(ieee_is_finite(u))) then
            stat = IC_ERR_OVERFLOW
            return
        end if
        v = 0.0_dp
    end subroutine kelvin_helmholtz

    !> Perfil analítico inicial de u amostrado nos centros das células.
    subroutine kelvin_helmholtz_scalar(grid, u0, pj, rj, ax, lambda_x, chi, stat)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: u0, pj, rj, ax, lambda_x
        real(dp), intent(out) :: chi(:, :)
        integer, intent(out) :: stat
        real(dp) :: profile(grid%ny), perturbation(grid%nx)
        integer :: i, j

        if (any(shape(chi) /= [grid%nx, grid%ny])) then
            stat = IC_ERR_FIELD
            return
        end if
        call jet_profile(grid%y_secondary, grid%ly, u0, pj, rj, profile, stat)
        if (stat /= IC_OK) return
        call jet_perturbation(grid%x_secondary, ax, lambda_x, perturbation, stat)
        if (stat /= IC_OK) return
        do j = 1, grid%ny
            do i = 1, grid%nx
                chi(i, j) = (1.0_dp + perturbation(i)) * profile(j)
            end do
        end do
    end subroutine kelvin_helmholtz_scalar

    !> Faixa de 21 colunas centrais do Exercício 12.6. Python: chi[nx//2-11 : nx//2+10].
    subroutine vortex_dipole_scalar(grid, chi, stat)
        type(grid_type), intent(in) :: grid
        real(dp), intent(out) :: chi(:, :)
        integer, intent(out) :: stat
        integer :: start

        if (grid%nx < 21) then
            stat = IC_ERR_GRID
            return
        end if
        if (any(shape(chi) /= [grid%nx, grid%ny])) then
            stat = IC_ERR_FIELD
            return
        end if
        stat = IC_OK
        chi = 0.0_dp
        start = grid%nx / 2 - 11
        chi(start + 1:start + 21, :) = 1.0_dp
    end subroutine vortex_dipole_scalar

    !> Escala gaussiana do vórtice: 0,4 sqrt(2) min(xv, yv, Lx - xv, Ly - yv).
    subroutine vortex_length(xv, yv, lx, ly, lv, stat)
        real(dp), intent(in) :: xv, yv, lx, ly
        real(dp), intent(out) :: lv
        integer, intent(out) :: stat

        lv = 0.0_dp
        stat = IC_ERR_PARAMETER
        if (.not. (finite_positive(lx) .and. finite_positive(ly))) return
        if (.not. (ieee_is_finite(xv) .and. ieee_is_finite(yv))) return
        if (.not. (0.0_dp < xv .and. xv < lx .and. 0.0_dp < yv .and. yv < ly)) return
        lv = 0.4_dp * sqrt(2.0_dp) * min(xv, yv, lx - xv, ly - yv)
        if (finite_positive(lv)) stat = IC_OK
    end subroutine vortex_length

    !> Função corrente gaussiana (eq. 12.65) em um ponto.
    elemental real(dp) function vortex_streamfunction(x, y, psi0, xv, yv, lv) result(psi)
        real(dp), intent(in) :: x, y, psi0, xv, yv, lv
        real(dp) :: r2

        r2 = (x - xv)**2 + (y - yv)**2
        psi = psi0 * exp(-r2 / lv**2)
    end function vortex_streamfunction

    !> Velocidades analíticas (eq. 12.66) em um ponto.
    elemental subroutine vortex_velocity(x, y, psi0, xv, yv, lv, u, v)
        real(dp), intent(in) :: x, y, psi0, xv, yv, lv
        real(dp), intent(out) :: u, v
        real(dp) :: psi

        psi = vortex_streamfunction(x, y, psi0, xv, yv, lv)
        u = (-2.0_dp) * (y - yv) / lv**2 * psi
        v = 2.0_dp * (x - xv) / lv**2 * psi
    end subroutine vortex_velocity

    !> Soma os vórtices nas faces próprias de u e v, sem projeção automática.
    subroutine superpose_vortices(grid, vortices, u, v, stat)
        type(grid_type), intent(in) :: grid
        type(vortex_type), intent(in) :: vortices(:)
        real(dp), intent(out) :: u(:, :), v(:, :)
        integer, intent(out) :: stat
        type(ieee_status_type) :: saved
        real(dp) :: lv, u_vortex, v_vortex
        logical :: raised
        integer :: k, i, j

        if (size(vortices) == 0) then
            stat = IC_ERR_PARAMETER
            return
        end if
        if (any(shape(u) /= [grid%nx, grid%ny]) .or. any(shape(v) /= [grid%nx, grid%ny])) then
            stat = IC_ERR_FIELD
            return
        end if
        u = 0.0_dp
        v = 0.0_dp
        do k = 1, size(vortices)
            if (.not. ieee_is_finite(vortices(k)%psi0)) then
                stat = IC_ERR_PARAMETER
                return
            end if
            call vortex_length(vortices(k)%xv, vortices(k)%yv, grid%lx, grid%ly, lv, stat)
            if (stat /= IC_OK) return
            call begin_raise_region(saved)
            do j = 1, grid%ny
                do i = 1, grid%nx
                    ! u nas faces (x_primary, y_secondary); v em (x_secondary, y_primary).
                    call vortex_velocity(grid%x_primary(i), grid%y_secondary(j), vortices(k)%psi0, &
                                         vortices(k)%xv, vortices(k)%yv, lv, u_vortex, v_vortex)
                    u(i, j) = u(i, j) + u_vortex
                    call vortex_velocity(grid%x_secondary(i), grid%y_primary(j), vortices(k)%psi0, &
                                         vortices(k)%xv, vortices(k)%yv, lv, u_vortex, v_vortex)
                    v(i, j) = v(i, j) + v_vortex
                end do
            end do
            call end_raise_region(saved, raised)
            if (raised) then
                stat = IC_ERR_OVERFLOW
                return
            end if
        end do
        if (.not. (all(ieee_is_finite(u)) .and. all(ieee_is_finite(v)))) stat = IC_ERR_OVERFLOW
    end subroutine superpose_vortices

    !> Casos 3 (dipolo) e 4 (dois dipolos em colisão) no domínio unitário.
    subroutine vortex_dipole(grid, caso, psi0, u, v, stat)
        type(grid_type), intent(in) :: grid
        integer, intent(in) :: caso
        real(dp), intent(in) :: psi0
        real(dp), intent(out) :: u(:, :), v(:, :)
        integer, intent(out) :: stat
        type(vortex_type) :: vortices(4)

        if (caso /= 3 .and. caso /= 4) then
            stat = IC_ERR_PARAMETER
            return
        end if
        if (grid%lx < 1.0_dp .or. grid%lx > 1.0_dp .or. grid%ly < 1.0_dp .or. grid%ly > 1.0_dp) then
            stat = IC_ERR_GRID
            return
        end if
        if (.not. finite_positive(psi0)) then
            stat = IC_ERR_PARAMETER
            return
        end if
        vortices(1) = vortex_type(psi0, 0.25_dp, 0.55_dp)
        vortices(2) = vortex_type(-psi0, 0.25_dp, 0.45_dp)
        vortices(3) = vortex_type(-psi0, 0.75_dp, 0.55_dp)
        vortices(4) = vortex_type(psi0, 0.75_dp, 0.45_dp)
        if (caso == 3) then
            call superpose_vortices(grid, vortices(1:2), u, v, stat)
        else
            call superpose_vortices(grid, vortices, u, v, stat)
        end if
    end subroutine vortex_dipole

    !> Projeta as velocidades iniciais por Poisson periódico, sem passo temporal.
    subroutine project_initial_velocity(u, v, grid, prepared, u_proj, v_proj, stat)
        real(dp), intent(in) :: u(:, :), v(:, :)
        type(grid_type), intent(in) :: grid
        type(poisson_fft_type), intent(in) :: prepared
        real(dp), intent(out) :: u_proj(:, :), v_proj(:, :)
        integer, intent(out) :: stat
        real(dp), allocatable :: rhs(:, :), phi(:, :), gx(:, :), gy(:, :)

        call check_scalar_field(u, grid, stat)
        if (stat == OPERATORS_OK) call check_scalar_field(v, grid, stat)
        if (stat /= OPERATORS_OK .or. any(shape(u_proj) /= [grid%nx, grid%ny]) &
            .or. any(shape(v_proj) /= [grid%nx, grid%ny])) then
            stat = IC_ERR_FIELD
            return
        end if
        if (prepared%nx /= grid%nx .or. prepared%ny /= grid%ny .or. prepared%dx < grid%dx &
            .or. prepared%dx > grid%dx .or. prepared%dy < grid%dy .or. prepared%dy > grid%dy) then
            stat = IC_ERR_GRID
            return
        end if
        allocate(rhs(grid%nx, grid%ny), phi(grid%nx, grid%ny), gx(grid%nx, grid%ny), gy(grid%nx, grid%ny))
        call divergence(u, v, grid, rhs, stat)
        if (stat /= OPERATORS_OK) then
            stat = IC_ERR_OVERFLOW
            return
        end if
        call solve_poisson_fft(rhs, prepared, phi, stat)
        if (stat /= POISSON_OK) then
            stat = IC_ERR_POISSON
            return
        end if
        call pressure_gradient(phi, grid, gx, gy, stat)
        if (stat /= OPERATORS_OK) then
            stat = IC_ERR_OVERFLOW
            return
        end if
        u_proj = u - gx
        v_proj = v - gy
        stat = IC_OK
    end subroutine project_initial_velocity

end module initial_conditions_mod
