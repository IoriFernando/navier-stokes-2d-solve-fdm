! Testes nativos de Taylor–Green (microetapa 10.13).
!
! Reproduz tests/test_taylor_green.py com o mesmo caso reduzido (32x32, Re = 10,
! dt = 0,01, 50 passos) e os mesmos limites: amostragem analítica nas posições
! escalonadas, divergência discreta inicial, vorticidade nos vértices, erros L2
! contínuos, decaimento e erro relativo da energia, quantidade de movimento,
! incompressibilidade, pressão de média nula e ordens espaciais e temporais
! acima de 1,9. A solução analítica é a de valida_taylor_green.py:
!   u = a sin x cos y, v = -a cos x sin y, p = a^2 (cos 2x + cos 2y) / 4,
!   omega = 2 a sin x sin y, a = exp(-2 t / Re), energia = pi^2 exp(-4 t / Re).
program test_taylor_green
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite, ieee_is_nan
    use, intrinsic :: iso_fortran_env, only: int64
    use precision_mod, only: dp
    use grid_mod
    use operators_mod, only: divergence, vorticity
    use navier_stokes_mod
    implicit none

    real(dp), parameter :: PI = acos(-1.0_dp), PERIODO = 2 * PI
    real(dp), parameter :: EPS = epsilon(1.0_dp)
    real(dp), parameter :: TOLERANCIA_DIV = 1.0e-12_dp
    integer :: failures

    failures = 0
    call test_inicializacao_analitica()
    call test_posicoes_escalonadas()
    call test_divergencia_discreta_inicial()
    call test_vorticidade_nos_vertices()
    call test_caso_reduzido()
    call test_convergencia_espacial()
    call test_convergencia_temporal_das_velocidades()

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

    subroutine malha(n, grid)
        integer, intent(in) :: n
        type(grid_type), intent(out) :: grid
        integer :: stat

        call create_grid(PERIODO, PERIODO, n, n, grid, stat)
        if (stat /= GRID_OK) error stop 'create_grid falhou'
    end subroutine malha

    !> Solução analítica nas posições nativas: u (x_p, y_s), v (x_s, y_p),
    !> p (x_s, y_s) e omega (x_p, y_p), como solucao_analitica do Python.
    subroutine analitica(grid, tempo, re, u, v, p, omega)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: tempo, re
        real(dp), intent(out) :: u(:, :), v(:, :), p(:, :), omega(:, :)
        real(dp) :: a
        integer :: i, j

        a = exp(-2 * tempo / re)
        do j = 1, grid%ny
            do i = 1, grid%nx
                u(i, j) = a * sin(grid%x_primary(i)) * cos(grid%y_secondary(j))
                v(i, j) = -a * cos(grid%x_secondary(i)) * sin(grid%y_primary(j))
                p(i, j) = 0.25_dp * a**2 * (cos(2 * grid%x_secondary(i)) + cos(2 * grid%y_secondary(j)))
                omega(i, j) = 2 * a * sin(grid%x_primary(i)) * sin(grid%y_primary(j))
            end do
        end do
    end subroutine analitica

    !> Norma L2 contínua discreta: sqrt(dx dy) ||e||_2 (_l2 do Python).
    real(dp) function l2(campo, grid)
        real(dp), intent(in) :: campo(:, :)
        type(grid_type), intent(in) :: grid

        l2 = sqrt(grid%dx * grid%dy) * norm2(campo)
    end function l2

    !> Erro L2 da pressão com a média da diferença removida (erros_l2 do Python).
    real(dp) function erro_pressao(p, p_exato, grid)
        real(dp), intent(in) :: p(:, :), p_exato(:, :)
        type(grid_type), intent(in) :: grid

        erro_pressao = l2((p - p_exato) - sum(p - p_exato) / size(p), grid)
    end function erro_pressao

    !> Integra Taylor–Green a partir da solução analítica em t = 0.
    subroutine integrar(grid, dt, re, passos, estado, dados)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt, re
        integer, intent(in) :: passos
        type(ns_state), intent(out) :: estado
        real(dp), allocatable, intent(out) :: dados(:, :)
        real(dp), dimension(grid%nx, grid%ny) :: u, v, p, omega
        integer :: stat

        call analitica(grid, 0.0_dp, re, u, v, p, omega)
        call solve_navier_stokes(u, v, p, grid, dt, re, passos, estado, dados, stat)
        if (stat /= NS_OK) error stop 'solve_navier_stokes falhou'
    end subroutine integrar

    subroutine test_inicializacao_analitica()
        type(grid_type) :: grid
        real(dp), dimension(32, 32) :: u, v, p, omega

        call malha(32, grid)
        call analitica(grid, 0.0_dp, 10.0_dp, u, v, p, omega)
        call check(abs(u(9, 1) - cos(PI / 32)) < 0.5e-7_dp .and. abs(v(1, 9) + cos(PI / 32)) < 0.5e-7_dp &
                   .and. abs(p(1, 1) - 0.5_dp * cos(PI / 16)) < 0.5e-7_dp &
                   .and. abs(omega(9, 9) - 2) < 0.5e-7_dp, 'valores analiticos em t = 0')
        call check(abs(PI**2 * exp(-4 * 0.0_dp / 10) - PI**2) < 0.5e-7_dp, 'energia analitica em t = 0')
    end subroutine test_inicializacao_analitica

    subroutine test_posicoes_escalonadas()
        integer, parameter :: N = 16
        type(grid_type) :: grid
        real(dp), dimension(N, N) :: u, v, p, omega
        real(dp) :: h, a, x, y, xc, yc, esperado(4), obtido(4)
        integer :: pontos(2, 3), k, i, j
        logical :: ok

        call malha(N, grid)
        call analitica(grid, 0.7_dp, 20.0_dp, u, v, p, omega)
        h = 2 * PI / N
        a = exp(-2 * 0.7_dp / 20)
        pontos = reshape([0, 0, 2, 5, N - 1, N - 1], [2, 3])
        ok = .true.
        do k = 1, 3
            i = pontos(1, k)
            j = pontos(2, k)
            x = i * h
            y = j * h
            xc = (i + 0.5_dp) * h
            yc = (j + 0.5_dp) * h
            esperado = [a * sin(x) * cos(yc), -a * cos(xc) * sin(y), &
                        a**2 * (cos(2 * xc) + cos(2 * yc)) / 4, 2 * a * sin(x) * sin(y)]
            obtido = [u(i + 1, j + 1), v(i + 1, j + 1), p(i + 1, j + 1), omega(i + 1, j + 1)]
            ok = ok .and. all(abs(obtido - esperado) < 0.5e-14_dp)
        end do
        call check(ok, 'campos amostrados nas posicoes escalonadas')
    end subroutine test_posicoes_escalonadas

    subroutine test_divergencia_discreta_inicial()
        type(grid_type) :: grid
        real(dp), allocatable, dimension(:, :) :: u, v, p, omega, div
        real(dp) :: escala
        integer :: k, n, stat
        logical :: ok

        ok = .true.
        do k = 1, 3
            n = 8 * 2**k
            call malha(n, grid)
            allocate(u(n, n), v(n, n), p(n, n), omega(n, n), div(n, n))
            call analitica(grid, 0.0_dp, 10.0_dp, u, v, p, omega)
            call divergence(u, v, grid, div, stat)
            escala = maxval(abs(u)) / grid%dx + maxval(abs(v)) / grid%dy
            ok = ok .and. stat == 0 .and. maxval(abs(div)) / escala <= TOLERANCIA_DIV
            deallocate(u, v, p, omega, div)
        end do
        call check(ok, 'divergencia discreta inicial em 16, 32 e 64')
    end subroutine test_divergencia_discreta_inicial

    subroutine test_vorticidade_nos_vertices()
        type(grid_type) :: grid
        real(dp), dimension(32, 32) :: u, v, p, omega, discreto
        real(dp) :: meio_h
        integer :: stat

        call malha(32, grid)
        call analitica(grid, 0.0_dp, 10.0_dp, u, v, p, omega)
        call vorticity(u, v, grid, discreto, stat)
        meio_h = grid%dx / 2
        call check(stat == 0 .and. maxval(abs(discreto - sin(meio_h) / meio_h * omega)) <= 1.0e-14_dp, &
                   'vorticidade discreta nos vertices')
    end subroutine test_vorticidade_nos_vertices

    subroutine test_caso_reduzido()
        real(dp), parameter :: DT = 0.01_dp, RE = 10.0_dp
        integer, parameter :: N = 32, PASSOS = 50
        type(grid_type) :: grid
        type(ns_state) :: inicial, meio, final
        real(dp), allocatable :: dados(:, :), dados_meio(:, :), dados_inicial(:, :)
        real(dp), dimension(N, N) :: u, v, p, omega, ue, ve, pe, oe, w
        real(dp) :: energia(0:PASSOS), exata(0:PASSOS), area, limite_momento, limite_p
        integer :: k, stat

        call malha(N, grid)
        call integrar(grid, DT, RE, PASSOS, final, dados)
        call integrar(grid, DT, RE, 25, meio, dados_meio)
        call integrar(grid, DT, RE, 0, inicial, dados_inicial)
        call check(size(dados, 2) == PASSOS + 1 .and. &
                   all(nint(dados(DIAG_ITERACAO, :)) == [(k, k = 0, PASSOS)]), 'contagem de avancos')
        ! Comparação bit a bit: em t = 0 há NaN, e < ou > com NaN interrompe o Debug.
        call check(all(transfer(dados_meio, 0_int64, size(dados_meio)) &
                       == transfer(dados(:, 0:25), 0_int64, size(dados_meio))) &
                   .and. abs(dados_meio(DIAG_TEMPO, 25) - 0.25_dp) <= 0.25_dp * EPS, &
                   'execucao de 25 passos coincide com o prefixo e t = 0,25')
        ! Em t = 0, divergência intermediária e resíduo são NaN (None no Python).
        call check(all(ieee_is_finite(dados(:, 1:))) .and. all(ieee_is_finite(dados(DIAG_DIVERGENCIA_MAX:, 0))) &
                   .and. ieee_is_nan(dados(DIAG_RESIDUO_POISSON, 0)), 'diagnosticos finitos e None em t = 0')

        call analitica(grid, PASSOS * DT, RE, ue, ve, pe, oe)
        call vorticity(final%u, final%v, grid, w, stat)
        call check(l2(final%u - ue, grid) < 1.0e-3_dp .and. l2(final%v - ve, grid) < 1.0e-3_dp, &
                   'erro L2 das velocidades abaixo de 1e-3')
        call check(l2(final%u, grid) < l2(inicial%u, grid) .and. l2(final%v, grid) < l2(inicial%v, grid), &
                   'normas das velocidades decrescem')
        call check(erro_pressao(final%p, pe, grid) < 1.0e-2_dp, 'erro L2 da pressao abaixo de 1e-2')
        call check(abs(erro_pressao(final%p + 2, pe, grid) - erro_pressao(final%p, pe, grid)) < 0.5e-14_dp, &
                   'erro da pressao invariante a constante')
        call check(stat == 0 .and. all(ieee_is_finite(w)) .and. all(ieee_is_finite(final%p)), &
                   'campos finais finitos')

        call analitica(grid, 0.0_dp, RE, u, v, p, omega)
        limite_p = 64 * EPS * max(1.0_dp, maxval(abs(p)))
        call check(maxval(abs(dados(DIAG_PRESSAO_MEDIA, :))) <= limite_p, 'pressao de media nula')

        energia = dados(DIAG_ENERGIA_CINETICA, :)
        exata = PI**2 * exp(-4 * dados(DIAG_TEMPO, :) / RE)
        call check(all(energia(1:) < energia(:PASSOS - 1)), 'energia estritamente decrescente')
        call check(maxval(abs(energia / exata - 1)) < 1.0e-3_dp, 'erro relativo da energia abaixo de 1e-3')

        area = grid%lx * grid%ly
        limite_momento = 64 * EPS * (PASSOS + 1) * area &
                         * max(1.0_dp, dados(DIAG_U_MAX, 0), dados(DIAG_V_MAX, 0))
        call check(maxval(abs(dados(DIAG_MOMENTO_X, :) - dados(DIAG_MOMENTO_X, 0))) <= limite_momento &
                   .and. maxval(abs(dados(DIAG_MOMENTO_Y, :) - dados(DIAG_MOMENTO_Y, 0))) <= limite_momento, &
                   'conservacao da quantidade de movimento')
        call check(abs(dados(DIAG_MOMENTO_X, 0)) < 1.0e-14_dp .and. abs(dados(DIAG_MOMENTO_Y, 0)) < 1.0e-14_dp, &
                   'quantidade de movimento inicial nula')
        call check(maxval(dados(DIAG_DIVERGENCIA_NORMALIZADA, 1:)) <= TOLERANCIA_DIV, &
                   'incompressibilidade apos os avancos')
        call check(maxval(dados(DIAG_DIVERGENCIA_INTERMEDIARIA, 1:)) &
                   > 100 * maxval(dados(DIAG_DIVERGENCIA_MAX, 1:)), 'projecao remove a divergencia intermediaria')
        call check(maxval(dados(DIAG_DIVERGENCIA_MAX, :)) < 1.0e-10_dp, 'divergencia abaixo de 1e-10 (etapa 9)')
    end subroutine test_caso_reduzido

    subroutine test_convergencia_espacial()
        type(grid_type) :: grid
        type(ns_state) :: estado
        real(dp), allocatable :: dados(:, :)
        real(dp), allocatable, dimension(:, :) :: ue, ve, pe, oe, w
        real(dp) :: erro(3, 2)
        integer :: k, n, stat

        do k = 1, 2
            n = 8 * 2**k
            call malha(n, grid)
            allocate(ue(n, n), ve(n, n), pe(n, n), oe(n, n), w(n, n))
            call integrar(grid, 0.005_dp, 10.0_dp, 100, estado, dados)
            call analitica(grid, 100 * 0.005_dp, 10.0_dp, ue, ve, pe, oe)
            call vorticity(estado%u, estado%v, grid, w, stat)
            erro(:, k) = [l2(estado%u - ue, grid), l2(estado%v - ve, grid), l2(w - oe, grid)]
            deallocate(ue, ve, pe, oe, w)
        end do
        call check(all(log(erro(:, 1) / erro(:, 2)) / log(2.0_dp) > 1.9_dp), &
                   'ordem espacial de u, v e omega acima de 1,9')
    end subroutine test_convergencia_espacial

    subroutine test_convergencia_temporal_das_velocidades()
        integer, parameter :: PASSOS(3) = [10, 20, 320]
        type(grid_type) :: grid
        type(ns_state) :: estados(3)
        real(dp), allocatable :: dados(:, :)
        real(dp) :: e1(2), e2(2)
        integer :: k

        call malha(16, grid)
        do k = 1, 3
            call integrar(grid, 1.0_dp / PASSOS(k), 10.0_dp, PASSOS(k), estados(k), dados)
        end do
        e1 = [l2(estados(1)%u - estados(3)%u, grid), l2(estados(1)%v - estados(3)%v, grid)]
        e2 = [l2(estados(2)%u - estados(3)%u, grid), l2(estados(2)%v - estados(3)%v, grid)]
        call check(all(log(e1 / e2) / log(2.0_dp) > 1.9_dp), 'ordem temporal de u e v acima de 1,9')
    end subroutine test_convergencia_temporal_das_velocidades

end program test_taylor_green
