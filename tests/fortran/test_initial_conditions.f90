! Testes nativos das condições iniciais (microetapa 10.14).
!
! Reproduz tests/test_initial_conditions.py (Kelvin-Helmholtz) e
! tests/test_vortex_initial_conditions.py (dipolos), com os mesmos valores e
! tolerâncias. As funções pontuais vortex_streamfunction e vortex_velocity são
! elementais e não validam parâmetros: no Fortran, a validação fica em
! vortex_length, superpose_vortices e vortex_dipole, que as chamam.
program test_initial_conditions
    use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan, ieee_is_finite
    use precision_mod, only: dp
    use grid_mod
    use operators_mod, only: divergence, vorticity
    use poisson_fft_mod, only: poisson_fft_type, prepare_poisson_fft
    use initial_conditions_mod
    implicit none

    real(dp), parameter :: PI = acos(-1.0_dp)
    integer :: failures
    real(dp) :: nan

    failures = 0
    nan = ieee_value(1.0_dp, ieee_quiet_nan)
    call test_perfil_e_perturbacao()
    call test_kelvin_helmholtz()
    call test_kelvin_helmholtz_invalidos()
    call test_escalares_iniciais()
    call test_vortice_analitico()
    call test_superposicao()
    call test_vorticidade_com_refinamento()
    call test_projecao()
    call test_simetria_e_intensidade()
    call test_dipolo_invalido()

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

    logical function equal(a, b)
        real(dp), intent(in) :: a(:, :), b(:, :)

        equal = .not. any(a < b .or. a > b)
    end function equal

    subroutine malha(lx, ly, nx, ny, grid)
        real(dp), intent(in) :: lx, ly
        integer, intent(in) :: nx, ny
        type(grid_type), intent(out) :: grid
        integer :: stat

        call create_grid(lx, ly, nx, ny, grid, stat)
        if (stat /= GRID_OK) error stop 'create_grid falhou'
    end subroutine malha

    subroutine test_perfil_e_perturbacao()
        real(dp) :: y(17), a(17), b(17), meia(2), x(5), p(5), xu(64), p1(64), p2(64)
        type(grid_type) :: grid
        integer :: k, stat, stat2

        y = [(k / 16.0_dp, k = 0, 16)]
        call jet_profile(y, 1.0_dp, 1.0_dp, 20.0_dp, 0.25_dp, a, stat)
        call jet_profile(1.0_dp - y, 1.0_dp, 1.0_dp, 20.0_dp, 0.25_dp, b, stat2)
        call check(stat == IC_OK .and. stat2 == IC_OK .and. all(abs(a - b) <= 0.0_dp), 'simetria do perfil')
        call jet_profile([0.25_dp, 0.75_dp], 1.0_dp, 1.0_dp, 20.0_dp, 0.25_dp, meia, stat)
        call check(all(abs(meia - 0.5_dp) <= 0.0_dp), 'meia velocidade nos limites do jato')
        x = [0.0_dp, 0.25_dp, 0.5_dp, 0.75_dp, 1.0_dp]
        call jet_perturbation(x, 0.5_dp, 1.0_dp, p, stat)
        call check(stat == IC_OK .and. all(abs(p - [0.0_dp, 0.5_dp, 0.0_dp, -0.5_dp, 0.0_dp]) <= 2.0e-16_dp), &
                   'perturbacao em pontos analiticos')
        call malha(2.0_dp, 1.0_dp, 64, 64, grid)
        xu = grid%x_primary
        call jet_perturbation(xu, 0.5_dp, 0.5_dp, p1, stat)
        call jet_perturbation(xu + grid%lx, 0.5_dp, 0.5_dp, p2, stat2)
        call check(all(abs(p1 - p2) <= 3.0e-15_dp), 'periodicidade da perturbacao (lambda 0,5)')
        call jet_perturbation(xu, 0.5_dp, 1.0_dp, p1, stat)
        call jet_perturbation(xu + grid%lx, 0.5_dp, 1.0_dp, p2, stat2)
        call check(all(abs(p1 - p2) <= 3.0e-15_dp), 'periodicidade da perturbacao (lambda 1)')
    end subroutine test_perfil_e_perturbacao

    subroutine test_kelvin_helmholtz()
        type(grid_type) :: grid, grid2
        real(dp) :: u(64, 64), v(64, 64), u2(48, 32), v2(48, 32), profile(64), expected
        integer :: stat, k, i, j, pontos(2, 4)
        logical :: ok

        call malha(2.0_dp, 1.0_dp, 64, 64, grid)
        ok = .true.
        do k = 1, 2
            call kelvin_helmholtz(grid, 1.0_dp, 20.0_dp, 0.25_dp, 0.5_dp, 1.0_dp / k, u, v, stat)
            ok = ok .and. stat == IC_OK .and. equal(u(:, 1:1), u(:, 64:64)) .and. all(abs(v) <= 0.0_dp)
        end do
        call check(ok, 'perfil periodico em y e v nulo')
        call malha(2.0_dp, 1.0_dp, 48, 32, grid2)
        call kelvin_helmholtz(grid2, 1.0_dp, 20.0_dp, 0.25_dp, 0.5_dp, 1.0_dp, u2, v2, stat)
        call check(stat == IC_OK .and. all(ieee_is_finite(u2)) .and. all(ieee_is_finite(v2)), &
                   'campos finitos em 48x32')
        call kelvin_helmholtz(grid, 1.0_dp, 20.0_dp, 0.25_dp, 0.5_dp, 1.0_dp, u, v, stat)
        pontos = reshape([0, 16, 8, 16, 16, 32, 48, 48], [2, 4])
        ok = .true.
        do k = 1, 4
            i = pontos(1, k) + 1
            j = pontos(2, k) + 1
            expected = 0.5_dp * (1.0_dp + tanh(10.0_dp * (1.0_dp - abs(0.5_dp - grid%y_secondary(j)) / 0.25_dp)))
            expected = expected * (1.0_dp + 0.5_dp * sin(2.0_dp * PI * grid%x_primary(i)))
            ok = ok .and. abs(u(i, j) - expected) <= 2.0e-16_dp .and. abs(v(i, j)) <= 0.0_dp
        end do
        call check(ok, 'valores analiticos do campo escalonado')
        call kelvin_helmholtz(grid, 1.0_dp, 20.0_dp, 0.25_dp, 0.0_dp, 1.0_dp, u, v, stat)
        call jet_profile(grid%y_secondary, 1.0_dp, 1.0_dp, 20.0_dp, 0.25_dp, profile, stat)
        call check(equal(u, spread(profile, 1, 64)), 'sem perturbacao recupera o perfil medio')
    end subroutine test_kelvin_helmholtz

    subroutine test_kelvin_helmholtz_invalidos()
        type(grid_type) :: grid
        real(dp) :: u(64, 64), v(64, 64)
        integer :: s1, s2, s3

        call malha(2.0_dp, 1.0_dp, 64, 64, grid)
        call kelvin_helmholtz(grid, 1.0_dp, 20.0_dp, 0.0_dp, 0.5_dp, 1.0_dp, u, v, s1)
        call kelvin_helmholtz(grid, 1.0_dp, 20.0_dp, 0.25_dp, nan, 1.0_dp, u, v, s2)
        call kelvin_helmholtz(grid, 1.0_dp, 20.0_dp, 0.25_dp, 0.5_dp, 0.7_dp, u, v, s3)
        call check(s1 == IC_ERR_PARAMETER .and. s2 == IC_ERR_PARAMETER .and. s3 == IC_ERR_PARAMETER, &
                   'parametros invalidos de Kelvin-Helmholtz')
    end subroutine test_kelvin_helmholtz_invalidos

    subroutine test_escalares_iniciais()
        type(grid_type) :: grid, pequena
        real(dp) :: chi(64, 64), chi_kh(64, 64), profile(64), perturbation(64), chi20(20, 20)
        integer :: stat, stat2

        call malha(1.0_dp, 1.0_dp, 64, 64, grid)
        call vortex_dipole_scalar(grid, chi, stat)
        ! Python chi[21:42, :] = 1 (start = 64 // 2 - 11 = 21) => Fortran 22:42.
        call check(stat == IC_OK .and. all(abs(chi(22:42, :) - 1.0_dp) <= 0.0_dp) &
                   .and. all(abs(chi(:21, :)) <= 0.0_dp) .and. all(abs(chi(43:, :)) <= 0.0_dp), &
                   'faixa central de 21 colunas')
        call malha(1.0_dp, 1.0_dp, 20, 20, pequena)
        call vortex_dipole_scalar(pequena, chi20, stat)
        call check(stat == IC_ERR_GRID, 'faixa exige ao menos 21 colunas')
        call malha(2.0_dp, 1.0_dp, 64, 64, grid)
        call kelvin_helmholtz_scalar(grid, 1.0_dp, 20.0_dp, 0.25_dp, 0.5_dp, 1.0_dp, chi_kh, stat)
        call jet_profile(grid%y_secondary, 1.0_dp, 1.0_dp, 20.0_dp, 0.25_dp, profile, stat2)
        call jet_perturbation(grid%x_secondary, 0.5_dp, 1.0_dp, perturbation, stat2)
        call check(stat == IC_OK .and. equal(chi_kh, spread(1.0_dp + perturbation, 2, 64) &
                   * spread(profile, 1, 64)), 'escalar de Kelvin-Helmholtz nos centros')
    end subroutine test_escalares_iniciais

    subroutine test_vortice_analitico()
        real(dp), parameter :: LV = 0.2_dp
        real(dp) :: lv_k, u, v, u_top, v_top, un, vn, pos(3), neg(3), centros(2, 4)
        integer :: k, stat
        logical :: ok

        centros = reshape([0.25_dp, 0.55_dp, 0.25_dp, 0.45_dp, 0.75_dp, 0.55_dp, 0.75_dp, 0.45_dp], [2, 4])
        ok = .true.
        do k = 1, 4
            call vortex_length(centros(1, k), centros(2, k), 1.0_dp, 1.0_dp, lv_k, stat)
            ok = ok .and. stat == IC_OK .and. abs(lv_k - 0.1_dp * sqrt(2.0_dp)) < 0.5e-7_dp
        end do
        call check(ok, 'escala dos quatro centros')
        ok = .true.
        call vortex_length(0.0_dp, 0.5_dp, 1.0_dp, 1.0_dp, lv_k, stat)
        ok = ok .and. stat == IC_ERR_PARAMETER
        call vortex_length(0.5_dp, 1.0_dp, 1.0_dp, 1.0_dp, lv_k, stat)
        ok = ok .and. stat == IC_ERR_PARAMETER
        call vortex_length(0.5_dp, 0.5_dp, 0.0_dp, 1.0_dp, lv_k, stat)
        ok = ok .and. stat == IC_ERR_PARAMETER
        call vortex_length(nan, 0.5_dp, 1.0_dp, 1.0_dp, lv_k, stat)
        call check(ok .and. stat == IC_ERR_PARAMETER, 'escala rejeita centros e dominio invalidos')

        call check(abs(vortex_streamfunction(0.4_dp, 0.6_dp, 0.01_dp, 0.4_dp, 0.6_dp, LV) - 0.01_dp) <= 0.0_dp &
                   .and. abs(vortex_streamfunction(0.4_dp + LV, 0.6_dp, 0.01_dp, 0.4_dp, 0.6_dp, LV) &
                             - 0.01_dp / exp(1.0_dp)) <= 2.0e-18_dp &
                   .and. abs(vortex_streamfunction(0.4_dp, 0.6_dp - LV, 0.01_dp, 0.4_dp, 0.6_dp, LV) &
                             - 0.01_dp / exp(1.0_dp)) <= 2.0e-18_dp, 'funcao corrente no centro e no raio')
        pos = vortex_streamfunction([0.3_dp, 0.4_dp, 0.5_dp], 0.6_dp, 0.01_dp, 0.4_dp, 0.6_dp, LV)
        neg = vortex_streamfunction([0.3_dp, 0.4_dp, 0.5_dp], 0.6_dp, -0.01_dp, 0.4_dp, 0.6_dp, LV)
        call check(all(abs(pos - pos(3:1:-1)) <= 2.0e-17_dp) .and. all(abs(neg + pos) <= 0.0_dp), &
                   'simetria e sinal da funcao corrente')

        call vortex_velocity(0.4_dp, 0.6_dp, 0.01_dp, 0.4_dp, 0.6_dp, LV, u, v)
        ok = abs(u) <= 0.0_dp .and. abs(v) <= 0.0_dp
        call vortex_velocity(0.5_dp, 0.6_dp, 0.01_dp, 0.4_dp, 0.6_dp, LV, u, v)
        ok = ok .and. abs(u) <= 0.0_dp .and. abs(v - 0.05_dp * exp(-0.25_dp)) <= 2.0e-17_dp .and. v > 0.0_dp
        call vortex_velocity(0.4_dp, 0.7_dp, 0.01_dp, 0.4_dp, 0.6_dp, LV, u_top, v_top)
        ok = ok .and. u_top < 0.0_dp .and. abs(v_top) <= 0.0_dp
        call vortex_velocity(0.5_dp, 0.6_dp, -0.01_dp, 0.4_dp, 0.6_dp, LV, un, vn)
        call check(ok .and. abs(un + u) <= 0.0_dp .and. abs(vn + v) <= 0.0_dp, &
                   'velocidade analitica e sentido de rotacao')
    end subroutine test_vortice_analitico

    subroutine test_superposicao()
        type(grid_type) :: grid, grid2
        type(vortex_type) :: caso4(4)
        real(dp), dimension(64, 64) :: u, v, ue, ve, uc, vc
        real(dp) :: u2(48, 32), v2(48, 32), lv, a, b
        integer :: stat, k, n_vortices, i, j, c
        logical :: ok

        call malha(1.0_dp, 1.0_dp, 64, 64, grid)
        caso4 = [vortex_type(0.01_dp, 0.25_dp, 0.55_dp), vortex_type(-0.01_dp, 0.25_dp, 0.45_dp), &
                 vortex_type(-0.01_dp, 0.75_dp, 0.55_dp), vortex_type(0.01_dp, 0.75_dp, 0.45_dp)]
        ok = .true.
        do c = 3, 4
            n_vortices = merge(2, 4, c == 3)
            ue = 0.0_dp
            ve = 0.0_dp
            do k = 1, n_vortices
                call vortex_length(caso4(k)%xv, caso4(k)%yv, 1.0_dp, 1.0_dp, lv, stat)
                do j = 1, 64
                    do i = 1, 64
                        call vortex_velocity(grid%x_primary(i), grid%y_secondary(j), caso4(k)%psi0, &
                                             caso4(k)%xv, caso4(k)%yv, lv, a, b)
                        ue(i, j) = ue(i, j) + a
                        call vortex_velocity(grid%x_secondary(i), grid%y_primary(j), caso4(k)%psi0, &
                                             caso4(k)%xv, caso4(k)%yv, lv, a, b)
                        ve(i, j) = ve(i, j) + b
                    end do
                end do
            end do
            call superpose_vortices(grid, caso4(:n_vortices), u, v, stat)
            call vortex_dipole(grid, c, 0.01_dp, uc, vc, k)
            ok = ok .and. stat == IC_OK .and. k == IC_OK .and. equal(u, ue) .and. equal(v, ve) &
                 .and. equal(uc, ue) .and. equal(vc, ve)
        end do
        call check(ok, 'superposicao independente e configuracoes 3 e 4')
        call superpose_vortices(grid, [vortex_type(0.0_dp, 0.5_dp, 0.5_dp)], u, v, stat)
        call check(stat == IC_OK .and. all(abs(u) <= 0.0_dp) .and. all(abs(v) <= 0.0_dp), 'intensidade nula')
        call malha(1.0_dp, 1.0_dp, 48, 32, grid2)
        call superpose_vortices(grid2, caso4(1:1), u2, v2, stat)
        call vortex_length(0.25_dp, 0.55_dp, 1.0_dp, 1.0_dp, lv, k)
        call vortex_velocity(grid2%x_primary(8), grid2%y_secondary(10), 0.01_dp, 0.25_dp, 0.55_dp, lv, a, b)
        ok = stat == IC_OK .and. abs(u2(8, 10) - a) <= 0.0_dp .and. all(ieee_is_finite(u2)) .and. all(ieee_is_finite(v2))
        call vortex_velocity(grid2%x_secondary(8), grid2%y_primary(10), 0.01_dp, 0.25_dp, 0.55_dp, lv, a, b)
        call check(ok .and. abs(v2(8, 10) - b) <= 0.0_dp, 'faces escalonadas em 48x32')
    end subroutine test_superposicao

    subroutine test_vorticidade_com_refinamento()
        type(grid_type) :: grid
        real(dp), allocatable, dimension(:, :) :: u, v, w
        real(dp) :: lv, erros(2), x, y, r2, exato, soma
        integer :: k, n, i, j, stat, contagem

        do k = 1, 2
            n = 16 * 2**k
            call malha(1.0_dp, 1.0_dp, n, n, grid)
            allocate(u(n, n), v(n, n), w(n, n))
            call superpose_vortices(grid, [vortex_type(0.01_dp, 0.5_dp, 0.5_dp)], u, v, stat)
            call vortex_length(0.5_dp, 0.5_dp, 1.0_dp, 1.0_dp, lv, stat)
            call vorticity(u, v, grid, w, stat)
            soma = 0.0_dp
            contagem = 0
            do j = 1, n
                do i = 1, n
                    x = grid%x_primary(i)
                    y = grid%y_primary(j)
                    if (abs(x - 0.5_dp) > 0.25_dp .or. abs(y - 0.5_dp) > 0.25_dp) cycle
                    r2 = (x - 0.5_dp)**2 + (y - 0.5_dp)**2
                    exato = 4.0_dp * vortex_streamfunction(x, y, 0.01_dp, 0.5_dp, 0.5_dp, lv) / lv**2 &
                            * (1.0_dp - r2 / lv**2)
                    soma = soma + (w(i, j) - exato)**2
                    contagem = contagem + 1
                end do
            end do
            erros(k) = sqrt(soma / contagem)
            deallocate(u, v, w)
        end do
        call check(erros(1) > 0.0_dp .and. erros(2) < 0.5_dp * erros(1), 'vorticidade interior melhora com refinamento')
    end subroutine test_vorticidade_com_refinamento

    subroutine test_projecao()
        type(grid_type) :: grid
        type(poisson_fft_type) :: prepared
        real(dp), dimension(64, 64) :: u, v, u0, v0, div, original_u
        integer :: c, stat, stat_div
        logical :: ok

        call malha(1.0_dp, 1.0_dp, 64, 64, grid)
        call prepare_poisson_fft(64, 64, grid%dx, grid%dy, prepared, stat)
        ok = stat == 0
        do c = 3, 4
            call vortex_dipole(grid, c, 0.01_dp, u, v, stat)
            original_u = u
            call divergence(u, v, grid, div, stat_div)
            ok = ok .and. maxval(abs(div)) > 0.0_dp
            call project_initial_velocity(u, v, grid, prepared, u0, v0, stat)
            call divergence(u0, v0, grid, div, stat_div)
            ok = ok .and. stat == IC_OK .and. maxval(abs(div)) < 1.0e-12_dp .and. equal(u, original_u) &
                 .and. all(ieee_is_finite(u0)) .and. all(ieee_is_finite(v0)) &
                 .and. abs(sum(u0) / size(u0) - sum(u) / size(u)) < 1.0e-10_dp &
                 .and. abs(sum(v0) / size(v0) - sum(v) / size(v)) < 1.0e-10_dp
        end do
        call check(ok, 'projecao dos casos 3 e 4 preserva entrada e medias')
    end subroutine test_projecao

    subroutine test_simetria_e_intensidade()
        type(grid_type) :: grid
        real(dp), dimension(64, 64) :: u3, v3, u4, v4, ua, va
        integer :: j, i_left, i_right, k, stat
        logical :: ok

        call malha(1.0_dp, 1.0_dp, 64, 64, grid)
        call vortex_dipole(grid, 3, 0.01_dp, u3, v3, stat)
        call vortex_dipole(grid, 4, 0.01_dp, u4, v4, stat)
        j = minloc(abs(grid%y_secondary - 0.5_dp), 1)
        i_left = minloc(abs(grid%x_primary - 0.25_dp), 1)
        i_right = minloc(abs(grid%x_primary - 0.75_dp), 1)
        ok = u3(i_left, j) > 0.0_dp .and. u4(i_left, j) > 0.0_dp .and. u4(i_right, j) < 0.0_dp
        ok = ok .and. all(abs(u3 - u3(:, 64:1:-1)) <= 2.0e-16_dp)
        ! Reflexão periódica: índice Python (-j) mod n => Fortran 66 - k para k >= 2.
        do k = 2, 64
            ok = ok .and. all(abs(v3(:, k) + v3(:, 66 - k)) <= 2.0e-16_dp) &
                 .and. all(abs(u4(k, :) + u4(66 - k, :)) <= 2.0e-16_dp)
        end do
        call check(ok, 'direcao induzida e simetria')
        ok = .true.
        do k = 3, 4
            call vortex_dipole(grid, k, 0.01_dp, u3, v3, stat)
            call vortex_dipole(grid, k, 0.1_dp, ua, va, stat)
            ok = ok .and. all(abs(ua - 10 * u3) <= 1.0e-14_dp) .and. all(abs(va - 10 * v3) <= 1.0e-14_dp)
        end do
        call check(ok, 'intensidade psi0 = 0,1 escala o campo por 10')
    end subroutine test_simetria_e_intensidade

    subroutine test_dipolo_invalido()
        type(grid_type) :: grid, retangular
        real(dp), dimension(64, 64) :: u, v
        integer :: s(9)

        call malha(1.0_dp, 1.0_dp, 64, 64, grid)
        call malha(2.0_dp, 1.0_dp, 64, 64, retangular)
        call superpose_vortices(grid, [vortex_type :: ], u, v, s(1))
        call superpose_vortices(grid, [vortex_type(nan, 0.5_dp, 0.5_dp)], u, v, s(2))
        call superpose_vortices(grid, [vortex_type(0.01_dp, 1.0_dp, 0.5_dp)], u, v, s(3))
        call vortex_dipole(grid, 2, 0.01_dp, u, v, s(4))
        call vortex_dipole(grid, 5, 0.01_dp, u, v, s(5))
        call vortex_dipole(retangular, 3, 0.01_dp, u, v, s(6))
        call vortex_dipole(grid, 3, 0.0_dp, u, v, s(7))
        call vortex_dipole(grid, 3, -0.1_dp, u, v, s(8))
        call vortex_dipole(grid, 3, nan, u, v, s(9))
        call check(all(s([1, 2, 3, 4, 5, 7, 8, 9]) == IC_ERR_PARAMETER) .and. s(6) == IC_ERR_GRID, &
                   'entradas invalidas dos dipolos')
    end subroutine test_dipolo_invalido

end program test_initial_conditions
