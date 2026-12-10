! Testes nativos do escalar passivo e dos diagnósticos dos casos (microetapa 10.12).
!
! Reproduz tests/test_passive_scalar.py na malha 2 x 1 com 32 x 24 células:
! fluxo conservativo e campo constante, constância e massa em 20 passos,
! difusão analítica com refinamento espacial, advecção-difusão analítica com
! refinamento temporal, histórico e diagnósticos e entradas inválidas. Os
! campos aleatórios do Python são substituídos por campos trigonométricos
! determinísticos. Acrescenta a preparação incompatível, a falha por overflow
! com o estado preservado e os diagnósticos de measure em campos conhecidos.
program test_passive_scalar
    use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan, ieee_positive_inf
    use precision_mod, only: dp
    use grid_mod
    use adi_mod, only: adi_type
    use reductions_mod, only: numpy_sum, numpy_mean
    use navier_stokes_mod, only: ns_state
    use passive_scalar_mod
    use case_diagnostics_mod
    implicit none

    real(dp), parameter :: PI = acos(-1.0_dp)
    real(dp), parameter :: PE = 1000.0_dp
    integer, parameter :: NX = 32, NY = 24
    type(grid_type) :: grid
    integer :: failures, stat

    failures = 0
    call create_grid(2.0_dp, 1.0_dp, NX, NY, grid, stat)

    call test_fluxo_conservativo_e_periodicidade()
    call test_constante_e_massa()
    call test_difusao_analitica_e_refinamento_espacial()
    call test_adveccao_difusao_analitica_e_refinamento_temporal()
    call test_historico_e_diagnosticos()
    call test_entradas_invalidas()
    call test_preparacao_incompativel_e_overflow()
    call test_measure()

    write(*, '(a, 1x, i0)') 'falhas', failures
    if (failures /= 0) error stop 1

contains

    subroutine check(condition, label)
        logical, intent(in) :: condition
        character(len=*), intent(in) :: label

        if (condition) then
            write(*, '(a, 1x, a)') 'ok', label
        else
            failures = failures + 1
            write(*, '(a, 1x, a)') 'FALHA', label
        end if
    end subroutine check

    !> Igualdade de valores (assert_array_equal); -0.0 e +0.0 são iguais.
    logical function equal(a, b)
        real(dp), intent(in) :: a(:, :), b(:, :)

        equal = .not. any(a < b .or. a > b)
    end function equal

    !> Modo de Fourier advectado e difundido: 0,4 + 0,2 e^(-k^2 t/Pe) sen(...).
    subroutine modo(g, tempo, u, v, chi)
        type(grid_type), intent(in) :: g
        real(dp), intent(in) :: tempo, u, v
        real(dp), intent(out) :: chi(:, :)
        real(dp) :: kx, ky, amplitude
        integer :: i, j

        kx = 2 * PI / g%lx
        ky = 2 * PI / g%ly
        amplitude = exp(-(kx**2 + ky**2) * tempo / PE)
        do j = 1, g%ny
            do i = 1, g%nx
                chi(i, j) = 0.4_dp + 0.2_dp * amplitude * sin(kx * (g%x_primary(i) - u * tempo) &
                                                              + ky * (g%y_primary(j) - v * tempo))
            end do
        end do
    end subroutine modo

    !> Evolui o modo inicial com velocidades uniformes (u, v) por n passos.
    subroutine evolve(g, dt, n, u, v, chi)
        type(grid_type), intent(in) :: g
        real(dp), intent(in) :: dt, u, v
        integer, intent(in) :: n
        real(dp), intent(out) :: chi(:, :)
        real(dp), allocatable :: vel_u(:, :), vel_v(:, :), chi0(:, :)
        type(scalar_state) :: estado, novo
        type(adi_type) :: prepared
        integer :: passo, stat_local

        allocate(vel_u(g%nx, g%ny), vel_v(g%nx, g%ny), chi0(g%nx, g%ny))
        vel_u = u
        vel_v = v
        call modo(g, 0.0_dp, 0.0_dp, 0.0_dp, chi0)
        call initial_scalar_state(chi0, vel_u, vel_v, g, estado, stat_local)
        call prepare_passive_scalar(g, dt, PE, prepared, stat_local)
        do passo = 1, n
            call advance_scalar(estado, vel_u, vel_v, g, dt, PE, prepared, novo, stat_local)
            if (stat_local /= SCALAR_OK) exit
            estado = novo
        end do
        call check(stat_local == SCALAR_OK, 'evolve sem erro')
        chi = estado%chi
    end subroutine evolve

    real(dp) function rms(a)
        real(dp), intent(in) :: a(:, :)

        rms = sqrt(numpy_mean(a**2))
    end function rms

    !> Campo trigonométrico não periódico em amplitude, no lugar do aleatório.
    subroutine campo(fase, f)
        real(dp), intent(in) :: fase
        real(dp), intent(out) :: f(:, :)
        integer :: i, j

        do j = 1, size(f, 2)
            do i = 1, size(f, 1)
                f(i, j) = sin(1.7_dp * i + fase) * cos(0.9_dp * j - fase) + 0.3_dp * cos(2.3_dp * i * j)
            end do
        end do
    end subroutine campo

    subroutine test_fluxo_conservativo_e_periodicidade()
        real(dp) :: chi(NX, NY), u(NX, NY), v(NX, NY), h(NX, NY)

        call campo(0.1_dp, chi)
        call campo(1.3_dp, u)
        call campo(2.9_dp, v)
        call convective_flux(chi, u, v, grid, h, stat)
        call check(stat == SCALAR_OK, 'fluxo: stat')
        call check(abs(numpy_sum(h)) < 1.0e-12_dp, 'fluxo: soma nula (forma conservativa)')
        chi = 0.7_dp
        u = 0.2_dp
        v = -0.1_dp
        call convective_flux(chi, u, v, grid, h, stat)
        call check(maxval(abs(h)) < 1.0e-14_dp, 'fluxo: campo constante em velocidade uniforme')
    end subroutine test_fluxo_conservativo_e_periodicidade

    subroutine test_constante_e_massa()
        real(dp) :: u(NX, NY), v(NX, NY), chi(NX, NY), diag(SCALAR_N_DIAGNOSTICS)
        type(scalar_state) :: estado, novo
        type(adi_type) :: prepared
        integer :: passo

        u = 0.3_dp
        v = -0.2_dp
        chi = 0.7_dp
        call initial_scalar_state(chi, u, v, grid, estado, stat)
        call prepare_passive_scalar(grid, 0.002_dp, PE, prepared, stat)
        do passo = 1, 20
            call advance_scalar(estado, u, v, grid, 0.002_dp, PE, prepared, novo, stat)
            if (stat /= SCALAR_OK) exit
            estado = novo
        end do
        call check(stat == SCALAR_OK, 'constante: 20 passos sem erro')
        call check(maxval(abs(estado%chi - 0.7_dp)) < 1.0e-12_dp, 'constante: chi preservado')
        call scalar_diagnostics(estado%chi, grid, diag, stat)
        call check(abs(diag(CHI_MASS) - 1.4_dp) < 1.0e-12_dp, 'constante: massa 1,4')
        call check(estado%step == 20, 'constante: contador de passos')
    end subroutine test_constante_e_massa

    subroutine test_difusao_analitica_e_refinamento_espacial()
        type(grid_type) :: g
        real(dp), allocatable :: numerico(:, :), exato(:, :)
        real(dp) :: erros(2)
        integer :: k, nxs(2), nys(2)

        nxs = [24, 48]
        nys = [18, 36]
        do k = 1, 2
            call create_grid(2.0_dp, 1.0_dp, nxs(k), nys(k), g, stat)
            allocate(numerico(nxs(k), nys(k)), exato(nxs(k), nys(k)))
            call evolve(g, 0.002_dp, 50, 0.0_dp, 0.0_dp, numerico)
            call modo(g, 0.1_dp, 0.0_dp, 0.0_dp, exato)
            erros(k) = rms(numerico - exato)
            deallocate(numerico, exato)
        end do
        call check(erros(2) < 0.35_dp * erros(1), 'difusão: refinamento espacial')
    end subroutine test_difusao_analitica_e_refinamento_espacial

    subroutine test_adveccao_difusao_analitica_e_refinamento_temporal()
        type(grid_type) :: g
        real(dp) :: exato(64, 48), referencia(64, 48), numerico(64, 48), erros(2), dts(2)
        integer :: k, passos(2)

        call create_grid(2.0_dp, 1.0_dp, 64, 48, g, stat)
        call modo(g, 0.08_dp, 0.3_dp, -0.2_dp, exato)
        call evolve(g, 0.0005_dp, 160, 0.3_dp, -0.2_dp, referencia)
        dts = [0.004_dp, 0.002_dp]
        passos = [20, 40]
        do k = 1, 2
            call evolve(g, dts(k), passos(k), 0.3_dp, -0.2_dp, numerico)
            erros(k) = rms(numerico - referencia)
            call check(rms(numerico - exato) < 3.0e-5_dp, 'advecção-difusão: erro analítico')
        end do
        call check(erros(2) < 0.35_dp * erros(1), 'advecção-difusão: refinamento temporal')
    end subroutine test_adveccao_difusao_analitica_e_refinamento_temporal

    subroutine test_historico_e_diagnosticos()
        real(dp) :: chi(NX, NY), u(NX, NY), v(NX, NY), flux0(NX, NY), diag(SCALAR_N_DIAGNOSTICS)
        type(scalar_state) :: estado, primeiro
        type(adi_type) :: prepared

        call modo(grid, 0.0_dp, 0.0_dp, 0.0_dp, chi)
        u = 0.2_dp
        v = 0.0_dp
        call initial_scalar_state(chi, u, v, grid, estado, stat)
        call check(.not. estado%has_previous .and. estado%step == 0, 'histórico: estado inicial')
        flux0 = estado%h_current
        call prepare_passive_scalar(grid, 0.001_dp, PE, prepared, stat)
        call advance_scalar(estado, u, v, grid, 0.001_dp, PE, prepared, primeiro, stat)
        call check(stat == SCALAR_OK, 'histórico: stat')
        call check(equal(estado%chi, chi), 'histórico: entrada preservada')
        call check(primeiro%has_previous .and. equal(primeiro%h_previous, flux0), &
                   'histórico: H_previous = H_current anterior')
        call check(primeiro%step == 1, 'histórico: passo 1')
        call scalar_diagnostics(primeiro%chi, grid, diag, stat, [0.2_dp, 0.6_dp])
        call check(abs(diag(CHI_MEAN) - 0.4_dp) < 1.0e-12_dp, 'diagnósticos: média 0,4')
        call check(diag(CHI_VARIANCE) > 0.0_dp, 'diagnósticos: variância positiva')
        call check(.not. (diag(CHI_BELOW_INITIAL) > 0.0_dp) .and. &
                   .not. (diag(CHI_ABOVE_INITIAL) > 0.0_dp), 'diagnósticos: dentro da faixa inicial')
        call scalar_diagnostics(primeiro%chi, grid, diag, stat, [0.3_dp, 0.5_dp])
        call check(abs(diag(CHI_BELOW_INITIAL) - (0.3_dp - diag(CHI_MINIMUM))) < 1.0e-15_dp &
                   .and. abs(diag(CHI_ABOVE_INITIAL) - (diag(CHI_MAXIMUM) - 0.5_dp)) < 1.0e-15_dp, &
                   'diagnósticos: violações da faixa')
    end subroutine test_historico_e_diagnosticos

    subroutine test_entradas_invalidas()
        real(dp) :: pes(4), zeros(NX, NY), h(NX, NY), errado(NX - 1, NY)
        type(adi_type) :: prepared
        integer :: k

        pes = [0.0_dp, -1.0_dp, ieee_value(1.0_dp, ieee_quiet_nan), &
               ieee_value(1.0_dp, ieee_positive_inf)]
        do k = 1, 4
            call prepare_passive_scalar(grid, 0.01_dp, pes(k), prepared, stat)
            call check(stat == SCALAR_ERR_PARAMETER, 'inválidos: Pe')
        end do
        call prepare_passive_scalar(grid, 0.01_dp, tiny(1.0_dp) / 4, prepared, stat)
        call check(stat == SCALAR_ERR_PARAMETER, 'inválidos: Pe subnormal (1/Pe excede a faixa)')
        zeros = 0.0_dp
        errado = 0.0_dp
        call convective_flux(errado, zeros, zeros, grid, h, stat)
        call check(stat == SCALAR_ERR_FIELD, 'inválidos: forma de chi')
        zeros(3, 4) = ieee_value(1.0_dp, ieee_quiet_nan)
        call convective_flux(zeros, zeros, zeros, grid, h, stat)
        call check(stat == SCALAR_ERR_FIELD, 'inválidos: chi não finito')
    end subroutine test_entradas_invalidas

    subroutine test_preparacao_incompativel_e_overflow()
        real(dp) :: chi(NX, NY), u(NX, NY), v(NX, NY)
        type(scalar_state) :: estado, novo
        type(adi_type) :: prepared

        call modo(grid, 0.0_dp, 0.0_dp, 0.0_dp, chi)
        u = 0.2_dp
        v = 0.1_dp
        call initial_scalar_state(chi, u, v, grid, estado, stat)
        call prepare_passive_scalar(grid, 0.001_dp, PE, prepared, stat)
        call advance_scalar(estado, u, v, grid, 0.002_dp, PE, prepared, novo, stat)
        call check(stat == SCALAR_ERR_PREPARED, 'incompatível: dt')
        call advance_scalar(estado, u, v, grid, 0.001_dp, 2 * PE, prepared, novo, stat)
        call check(stat == SCALAR_ERR_PREPARED, 'incompatível: Pe')
        ! Fluxos opostos e gigantes: o AB2 excede a faixa de float64.
        estado%h_current = 1.0e308_dp
        allocate(estado%h_previous(NX, NY))
        estado%h_previous = -1.0e308_dp
        estado%has_previous = .true.
        call advance_scalar(estado, u, v, grid, 0.001_dp, PE, prepared, novo, stat)
        call check(stat == SCALAR_ERR_OVERFLOW, 'overflow: stat de erro')
        call check(equal(estado%chi, chi), 'overflow: estado de entrada preservado')
        u = 1.0e300_dp
        chi = 1.0e300_dp
        call convective_flux(chi, u, v, grid, estado%h_current, stat)
        call check(stat == SCALAR_ERR_OVERFLOW, 'overflow: fluxo')
    end subroutine test_preparacao_incompativel_e_overflow

    subroutine test_measure()
        type(ns_state) :: estado
        real(dp) :: data(MEASURE_N), dt
        integer :: i, j

        allocate(estado%u(NX, NY), estado%v(NX, NY), estado%p(NX, NY))
        estado%u = 0.3_dp
        estado%v = -0.4_dp
        estado%p = 0.0_dp
        estado%tempo = 0.25_dp
        estado%iteracao = 7
        dt = 0.01_dp
        call measure(estado, grid, dt, data, stat)
        call check(stat == MEASURE_OK, 'measure: stat')
        call check(nint(data(M_STEP)) == 7 .and. abs(data(M_TIME) - 0.25_dp) < 1.0e-15_dp &
                   .and. abs(data(M_DT) - dt) < 1.0e-18_dp, 'measure: passo, tempo e dt')
        call check(abs(data(M_CFL) - dt * (0.3_dp / grid%dx + 0.4_dp / grid%dy)) < 1.0e-15_dp, &
                   'measure: CFL')
        call check(data(M_DIV_MAX) < 1.0e-15_dp .and. data(M_DIV_L2) < 1.0e-15_dp &
                   .and. data(M_ENSTROPHY) < 1.0e-28_dp, 'measure: uniforme sem divergência nem vorticidade')
        call check(abs(data(M_VELOCITY_MAX) - 0.5_dp) < 1.0e-15_dp, 'measure: |u| máximo nos centros')
        call check(abs(data(M_KINETIC_ENERGY) - 0.125_dp) < 1.0e-15_dp, 'measure: energia 0,5 <u²+v²>')
        call check(abs(data(M_U_MEAN) - 0.3_dp) < 1.0e-15_dp .and. &
                   abs(data(M_V_MEAN) + 0.4_dp) < 1.0e-15_dp, 'measure: médias')

        ! u = sen(2 pi y), v = 0: vorticidade -du/dy nos vértices e enstrofia
        ! discreta conferida com a fórmula direta.
        do j = 1, NY
            do i = 1, NX
                estado%u(i, j) = sin(2 * PI * grid%y_primary(j))
            end do
        end do
        estado%v = 0.0_dp
        call measure(estado, grid, dt, data, stat)
        call check(stat == MEASURE_OK .and. data(M_DIV_MAX) < 1.0e-14_dp, 'measure: cisalhamento solenoidal')
        call check(abs(data(M_ENSTROPHY) - 0.5_dp * numpy_mean(vertice_omega(estado%u)**2)) &
                   < 1.0e-14_dp, 'measure: enstrofia')

        estado%u = 1.0e200_dp
        call measure(estado, grid, dt, data, stat)
        call check(stat == MEASURE_ERR_NONFINITE, 'measure: diagnóstico não finito')
    end subroutine test_measure

    !> -(u(j) - u(j-1))/dy no vértice sudoeste, com v nulo.
    function vertice_omega(u) result(omega)
        real(dp), intent(in) :: u(:, :)
        real(dp) :: omega(size(u, 1), size(u, 2))
        integer :: i, j

        do j = 1, size(u, 2)
            do i = 1, size(u, 1)
                omega(i, j) = -(u(i, j) - u(i, grid%im_y(j))) / grid%dy
            end do
        end do
    end function vertice_omega

end program test_passive_scalar
