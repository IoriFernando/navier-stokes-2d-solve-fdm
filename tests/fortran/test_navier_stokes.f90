! Testes nativos do solver de Navier-Stokes (microetapa 10.11).
!
! Reproduz tests/test_navier_stokes.py com o caso acoplado 8x6 de
! experiments/solver/validacao/valida_integracao.py (DT = 0,01, Re = 10):
! repouso e velocidades uniformes preservados, histórico convectivo, divergência
! intermediária corrigida, composição dos módulos e eq. 12.20, pressão de média
! nula, conservação da quantidade de movimento, diagnósticos conferidos com os
! campos, tempo e iterações, zero passos, entradas inválidas e preservação do
! estado de entrada quando o avanço falha.
program test_navier_stokes
    use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan, ieee_positive_inf, ieee_is_nan, ieee_is_finite
    use precision_mod, only: dp
    use grid_mod
    use operators_mod, only: divergence, laplacian
    use convection_mod, only: convective_terms
    use predictor_mod, only: predictor
    use poisson_fft_mod, only: poisson_fft_type, prepare_poisson_fft
    use projection_mod, only: project_velocity
    use navier_stokes_mod
    implicit none

    real(dp), parameter :: PI = acos(-1.0_dp)
    real(dp), parameter :: DT = 0.01_dp, RE = 10.0_dp
    integer, parameter :: NX = 8, NY = 6
    type(grid_type) :: grid
    real(dp) :: u0(NX, NY), v0(NX, NY), p0(NX, NY), zero(NX, NY)
    integer :: failures, stat

    failures = 0
    call create_grid(2 * PI, 2 * PI, NX, NY, grid, stat)
    call caso_acoplado()
    zero = 0.0_dp

    call test_repouso_e_uniforme()
    call test_historico_convectivo()
    call test_composicao_e_equacao_12_20()
    call test_pressao_media_nula()
    call test_conservacao_do_momento()
    call test_diagnosticos_e_tempo()
    call test_zero_passos()
    call test_entradas_invalidas()
    call test_estado_preservado_na_falha()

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

    !> Velocidades discretamente solenoidais e pressão não uniforme.
    subroutine caso_acoplado()
        real(dp) :: psi(NX, NY), x, y
        integer :: i, j

        do j = 1, NY
            do i = 1, NX
                x = 2 * PI * grid%x_primary(i) / grid%lx
                y = 2 * PI * grid%y_primary(j) / grid%ly
                psi(i, j) = 0.18_dp * sin(x) * cos(y) + 0.07_dp * cos(2 * x) * sin(y)
            end do
        end do
        do j = 1, NY
            do i = 1, NX
                u0(i, j) = (psi(i, grid%ip_y(j)) - psi(i, j)) / grid%dy + 0.30_dp
                v0(i, j) = -(psi(grid%ip_x(i), j) - psi(i, j)) / grid%dx - 0.20_dp
                x = grid%x_secondary(i)
                y = grid%y_secondary(j)
                p0(i, j) = 0.30_dp * sin(x) * cos(y) + 0.10_dp * cos(2 * x + y)
            end do
        end do
    end subroutine caso_acoplado

    subroutine test_repouso_e_uniforme()
        type(ns_state) :: estado
        real(dp), allocatable :: dados(:, :)

        call solve_navier_stokes(zero, zero, zero + 3, grid, DT, RE, 3, estado, dados, stat)
        call check(stat == NS_OK .and. equal(estado%u, zero) .and. equal(estado%v, zero) &
                   .and. equal(estado%p, zero) .and. equal(estado%hu, zero) &
                   .and. equal(estado%hv, zero), 'estado de repouso preservado')
        call check(all(.not. (dados(DIAG_ENERGIA_CINETICA, :) > 0.0_dp)), 'energia nula no repouso')
        call solve_navier_stokes(zero + 2, zero - 1, zero, grid, DT, RE, 4, estado, dados, stat)
        call check(stat == NS_OK .and. equal(estado%u, zero + 2) .and. equal(estado%v, zero - 1), &
                   'velocidades uniformes preservadas')
        call check(all(.not. (dados(DIAG_ENERGIA_CINETICA, :) > dados(DIAG_ENERGIA_CINETICA, 0) &
                              .or. dados(DIAG_ENERGIA_CINETICA, :) < dados(DIAG_ENERGIA_CINETICA, 0))), &
                   'energia constante com velocidades uniformes')
    end subroutine test_repouso_e_uniforme

    subroutine test_historico_convectivo()
        type(ns_prepared) :: preparado
        type(ns_state) :: inicial, primeiro, segundo
        real(dp), allocatable :: dados(:, :)
        real(dp) :: hu(NX, NY), hv(NX, NY)

        call prepare_navier_stokes(grid, DT, RE, preparado, stat)
        call solve_navier_stokes(u0, v0, p0, grid, DT, RE, 0, inicial, dados, stat)
        call check(stat == NS_OK .and. .not. inicial%has_history, 'estado inicial sem historico')
        call advance_step(inicial, grid, DT, RE, preparado, primeiro, stat)
        call convective_terms(u0, v0, grid, hu, hv, stat)
        call check(primeiro%has_history .and. equal(primeiro%hu, hu) .and. equal(primeiro%hv, hv), &
                   'historico armazena os termos atuais')
        call advance_step(primeiro, grid, DT, RE, preparado, segundo, stat)
        call convective_terms(primeiro%u, primeiro%v, grid, hu, hv, stat)
        call check(stat == NS_OK .and. equal(segundo%hu, hu) .and. equal(segundo%hv, hv), &
                   'segundo passo atualiza o historico')
    end subroutine test_historico_convectivo

    subroutine test_composicao_e_equacao_12_20()
        type(ns_prepared) :: preparado
        type(ns_state) :: inicial, estado
        real(dp), allocatable :: dados(:, :)
        real(dp), dimension(NX, NY) :: us, vs, hu, hv, u, v, p, phi, div, lap, esperado

        call prepare_navier_stokes(grid, DT, RE, preparado, stat)
        call solve_navier_stokes(u0, v0, p0, grid, DT, RE, 0, inicial, dados, stat)
        call predictor(inicial%u, inicial%v, inicial%p, grid, DT, RE, us, vs, hu, hv, stat, &
                       prepared=preparado%adi)
        call project_velocity(us, vs, inicial%p, grid, DT, RE, preparado%poisson, u, v, p, phi, stat)
        call advance_step(inicial, grid, DT, RE, preparado, estado, stat)
        call check(stat == NS_OK .and. maxval(abs(estado%u - u)) <= 1.0e-14_dp &
                   .and. maxval(abs(estado%v - v)) <= 1.0e-14_dp &
                   .and. maxval(abs(estado%p - (p - sum(p) / size(p)))) <= 1.0e-14_dp, &
                   'avanco concorda com a composicao dos modulos')
        call divergence(us, vs, grid, div, stat)
        call check(maxval(abs(div)) > 1.0e-5_dp .and. &
                   .not. (abs(estado%divergencia_intermediaria - maxval(abs(div))) > 0.0_dp), &
                   'divergencia intermediaria registrada')
        call laplacian(phi, grid, lap, stat)
        esperado = inicial%p + phi - DT / (2 * RE) * lap
        call check(maxval(abs(DT / (2 * RE) * lap)) > 1.0e-5_dp .and. &
                   maxval(abs(estado%p - (esperado - sum(esperado) / size(esperado)))) <= 1.0e-14_dp, &
                   'eq. 12.20 com correcao difusiva da pressao')
        call check(estado%residuo_poisson <= 1.0e-12_dp * maxval(abs(div / DT)), &
                   'residuo do Poisson')
        call solve_navier_stokes(u0, v0, p0, grid, DT, RE, 1, estado, dados, stat)
        call check(dados(DIAG_DIVERGENCIA_NORMALIZADA, 1) <= 1.0e-12_dp, 'campo corrigido incompressivel')
    end subroutine test_composicao_e_equacao_12_20

    subroutine test_pressao_media_nula()
        type(ns_state) :: estado
        real(dp), allocatable :: dados(:, :)

        call solve_navier_stokes(u0, v0, p0 + 3, grid, DT, RE, 3, estado, dados, stat)
        call check(stat == NS_OK .and. abs(sum(estado%p) / size(estado%p)) <= 1.0e-14_dp &
                   .and. all(abs(dados(DIAG_PRESSAO_MEDIA, :)) <= 1.0e-14_dp), &
                   'pressao de media nula inclusive na inicializacao')
    end subroutine test_pressao_media_nula

    subroutine test_conservacao_do_momento()
        type(ns_state) :: estado
        real(dp), allocatable :: dados(:, :)
        real(dp) :: escala, limite
        integer, parameter :: PASSOS = 20

        call solve_navier_stokes(u0, v0, p0, grid, DT, RE, PASSOS, estado, dados, stat)
        escala = grid%lx * grid%ly * max(1.0_dp, dados(DIAG_U_MAX, 0), dados(DIAG_V_MAX, 0))
        limite = 64 * epsilon(1.0_dp) * (PASSOS + 1) * escala
        call check(stat == NS_OK .and. abs(dados(DIAG_MOMENTO_X, 0)) > 1.0_dp &
                   .and. abs(dados(DIAG_MOMENTO_Y, 0)) > 1.0_dp &
                   .and. all(abs(dados(DIAG_MOMENTO_X, :) - dados(DIAG_MOMENTO_X, 0)) <= limite) &
                   .and. all(abs(dados(DIAG_MOMENTO_Y, :) - dados(DIAG_MOMENTO_Y, 0)) <= limite), &
                   'conservacao global da quantidade de movimento')
    end subroutine test_conservacao_do_momento

    subroutine test_diagnosticos_e_tempo()
        type(ns_state) :: estado
        real(dp), allocatable :: dados(:, :)
        real(dp) :: div(NX, NY), d, escala, area
        integer :: n

        call solve_navier_stokes(u0, v0, p0, grid, DT, RE, 2, estado, dados, stat)
        call divergence(estado%u, estado%v, grid, div, stat)
        d = maxval(abs(div))
        escala = maxval(abs(estado%u)) / grid%dx + maxval(abs(estado%v)) / grid%dy
        area = grid%dx * grid%dy
        call check(abs(dados(DIAG_DIVERGENCIA_MAX, 2) - d) <= 2.0e-14_dp &
                   .and. abs(dados(DIAG_DIVERGENCIA_NORMALIZADA, 2) - d / escala) <= 2.0e-14_dp &
                   .and. abs(dados(DIAG_ENERGIA_CINETICA, 2) &
                             - 0.5_dp * area * sum(estado%u**2 + estado%v**2)) <= 2.0e-14_dp &
                   .and. abs(dados(DIAG_MOMENTO_X, 2) - area * sum(estado%u)) <= 2.0e-14_dp &
                   .and. abs(dados(DIAG_MOMENTO_Y, 2) - area * sum(estado%v)) <= 2.0e-14_dp &
                   .and. abs(dados(DIAG_CFL, 2) - DT * escala) <= 2.0e-14_dp &
                   .and. abs(dados(DIAG_PRESSAO_MEDIA, 2) - sum(estado%p) / size(estado%p)) <= 2.0e-14_dp, &
                   'diagnosticos conferidos com os campos')

        call solve_navier_stokes(u0, v0, p0, grid, DT, RE, 12, estado, dados, stat)
        call check(stat == NS_OK .and. all([(nint(dados(DIAG_ITERACAO, n)) == n, n = 0, 12)]) &
                   .and. all([(abs(dados(DIAG_TEMPO, n) - DT * n) <= 1.0e-15_dp, n = 0, 12)]) &
                   .and. estado%iteracao == 12, 'tempo e iteracoes consistentes')
        call check(maxval(abs(estado%u - u0)) > 1.0e-5_dp .and. all(ieee_is_finite(dados(:, 1:))) &
                   .and. all(ieee_is_finite(dados(DIAG_DIVERGENCIA_MAX:, 0))), &
                   'campos evoluem e diagnosticos finitos')
    end subroutine test_diagnosticos_e_tempo

    subroutine test_zero_passos()
        type(ns_state) :: estado
        real(dp), allocatable :: dados(:, :)

        call solve_navier_stokes(u0, v0, p0 + 2, grid, DT, RE, 0, estado, dados, stat)
        call check(stat == NS_OK .and. size(dados, 2) == 1 .and. estado%iteracao == 0 &
                   .and. .not. (abs(estado%tempo) > 0.0_dp) .and. .not. estado%has_history &
                   .and. .not. allocated(estado%hu), 'zero passos retorna so o estado inicial')
        call check(ieee_is_nan(dados(DIAG_DIVERGENCIA_INTERMEDIARIA, 0)) &
                   .and. ieee_is_nan(dados(DIAG_RESIDUO_POISSON, 0)), 'diagnosticos ausentes em t = 0')
        call check(equal(estado%u, u0) .and. equal(estado%v, v0) &
                   .and. maxval(abs(estado%p - (p0 - sum(p0) / size(p0)))) <= 1.0e-14_dp, &
                   'campos iniciais copiados e pressao centrada')
    end subroutine test_zero_passos

    subroutine test_entradas_invalidas()
        type(ns_state) :: estado
        type(grid_type) :: invalida
        real(dp), allocatable :: dados(:, :)
        real(dp) :: nan, divergente(NX, NY), transposto(NY, NX)
        real(dp) :: dts(4), res(4)
        integer :: k

        nan = ieee_value(1.0_dp, ieee_quiet_nan)
        dts = [0.0_dp, nan, DT, DT]
        res = [RE, RE, -1.0_dp, ieee_value(1.0_dp, ieee_positive_inf)]
        do k = 1, 4
            call solve_navier_stokes(u0, v0, p0, grid, dts(k), res(k), 1, estado, dados, stat)
            call check(stat == NS_ERR_PARAMETER, 'dt ou Re invalidos')
        end do
        call solve_navier_stokes(u0, v0, p0, grid, DT, RE, -1, estado, dados, stat)
        call check(stat == NS_ERR_PARAMETER, 'numero de passos negativo')
        transposto = 0.0_dp
        call solve_navier_stokes(u0, transposto, p0, grid, DT, RE, 1, estado, dados, stat)
        call check(stat == NS_ERR_FIELD, 'campo com forma transposta')
        call solve_navier_stokes(u0, v0, p0 + nan, grid, DT, RE, 1, estado, dados, stat)
        call check(stat == NS_ERR_FIELD, 'campo nao finito')
        divergente = 0.0_dp
        divergente(1, 1) = 1.0_dp
        call solve_navier_stokes(divergente, zero, zero, grid, DT, RE, 1, estado, dados, stat)
        call check(stat == NS_ERR_DIVERGENCE, 'campo inicial divergente')
        invalida = grid
        invalida%dx = 0.0_dp
        call solve_navier_stokes(u0, v0, p0, invalida, DT, RE, 0, estado, dados, stat)
        call check(stat == NS_ERR_GRID, 'espacamento nulo')
    end subroutine test_entradas_invalidas

    subroutine test_estado_preservado_na_falha()
        type(ns_prepared) :: preparado
        type(ns_state) :: inicial, anterior, copia, novo
        type(grid_type) :: outra
        real(dp), allocatable :: dados(:, :)

        call prepare_navier_stokes(grid, DT, RE, preparado, stat)
        call solve_navier_stokes(u0, v0, p0, grid, DT, RE, 0, inicial, dados, stat)
        call advance_step(inicial, grid, DT, RE, preparado, anterior, stat)
        copia = anterior
        ! Poisson preparado para outra malha: a projeção falha.
        call create_grid(1.0_dp, 1.0_dp, NX, NY + 2, outra, stat)
        call prepare_poisson_fft(NX, NY + 2, outra%dx, outra%dy, preparado%poisson, stat)
        call advance_step(anterior, grid, DT, RE, preparado, novo, stat)
        call check(stat == NS_ERR_PROJECTION, 'falha da projecao informada')
        ! Velocidades enormes: overflow nos termos convectivos.
        call prepare_navier_stokes(grid, DT, RE, preparado, stat)
        anterior%u(1, 1) = 1.0e300_dp
        copia%u(1, 1) = 1.0e300_dp
        call advance_step(anterior, grid, DT, RE, preparado, novo, stat)
        call check(stat == NS_ERR_PREDICTOR, 'overflow no preditor informado sem interrupcao')
        call check(equal(anterior%u, copia%u) .and. equal(anterior%v, copia%v) &
                   .and. equal(anterior%p, copia%p) .and. equal(anterior%hu, copia%hu) &
                   .and. equal(anterior%hv, copia%hv) .and. anterior%iteracao == copia%iteracao, &
                   'estado anterior preservado quando o avanco falha')
    end subroutine test_estado_preservado_na_falha

end program test_navier_stokes
