! Testes nativos de convecção, Adams-Bashforth e preditor (microetapa 10.10).
!
! Reproduz casos de tests/test_convection.py, tests/test_time_integration.py
! e tests/test_predictor.py: campos nulos e uniformes, periodicidade do fluxo
! misto nas bordas (valores exatos), estêncil escalar independente (8 eps),
! conservação global, AB2 com resultado conhecido e o preditor com histórico,
! gradiente de pressão contra o autovalor discreto e entradas inválidas.
program test_predictor
    use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan
    use precision_mod, only: dp
    use grid_mod
    use convection_mod
    use time_integration_mod
    use adi_mod, only: adi_type, prepare_adi
    use predictor_mod
    implicit none

    real(dp), parameter :: PI = acos(-1.0_dp)
    integer :: failures

    failures = 0
    call test_conveccao_nula_e_uniforme()
    call test_periodicidade_nas_bordas_e_no_vertice()
    call test_estencil_escalar_independente()
    call test_conservacao_global()
    call test_adams_bashforth()
    call test_preditor_casos_exatos()
    call test_gradiente_de_pressao_nas_faces()
    call test_preditor_invalido()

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

    !> Igualdade de valores, como assert_array_equal (-0.0 igual a +0.0):
    !! -(0 + 0) produz -0.0 nos dois códigos.
    logical function same_bits(a, b)
        real(dp), intent(in) :: a(:, :), b(:, :)

        same_bits = all(shape(a) == shape(b))
        if (same_bits) same_bits = .not. any(a < b .or. a > b)
    end function same_bits

    subroutine test_conveccao_nula_e_uniforme()
        type(grid_type) :: grid
        real(dp), dimension(4, 3) :: zero, u, v, hu, hv
        integer :: stat

        call create_grid(2.0_dp, 3.0_dp, 4, 3, grid, stat)
        zero = 0.0_dp
        call convective_terms(zero, zero, grid, hu, hv, stat)
        call check(stat == CONVECTION_OK .and. same_bits(hu, zero) .and. same_bits(hv, zero), &
                   'conveccao de campo nulo')
        u = 1.25_dp
        v = -0.75_dp
        call convective_terms(u, v, grid, hu, hv, stat)
        call check(same_bits(hu, zero) .and. same_bits(hv, zero), 'conveccao de campo uniforme')
    end subroutine test_conveccao_nula_e_uniforme

    !> u[0,-1] = 2 e v[-1,0] = 4 (Python) atravessam as bordas no fluxo misto.
    subroutine test_periodicidade_nas_bordas_e_no_vertice()
        type(grid_type) :: grid
        real(dp), dimension(4, 3) :: u, v, hu, hv, ehu, ehv
        integer :: stat

        call create_grid(2.0_dp, 3.0_dp, 4, 3, grid, stat)
        u = 0.0_dp
        v = 0.0_dp
        u(1, 3) = 2.0_dp
        v(4, 1) = 4.0_dp
        ehu = 0.0_dp
        ehu(2, 3) = 2.0_dp
        ehu(4, 3) = -2.0_dp
        ehu(1, 1) = 2.0_dp
        ehu(1, 3) = -2.0_dp
        ehv = 0.0_dp
        ehv(4, 2) = 4.0_dp
        ehv(4, 3) = -4.0_dp
        ehv(4, 1) = -4.0_dp
        ehv(1, 1) = 4.0_dp
        call convective_terms(u, v, grid, hu, hv, stat)
        call check(same_bits(hu, ehu) .and. same_bits(hv, ehv), 'periodicidade do fluxo misto')
    end subroutine test_periodicidade_nas_bordas_e_no_vertice

    !> _scalar_stencil de tests/test_convection.py, com índices por módulo.
    subroutine test_estencil_escalar_independente()
        type(grid_type) :: grid
        real(dp), dimension(7, 5) :: u, v, hu, hv, ehu, ehv
        real(dp) :: ue, uw, vn, vs, corner, north, east
        integer :: stat, i, j, ie, iw, jn, js

        call create_grid(2.3_dp, 1.7_dp, 7, 5, grid, stat)
        do j = 1, 5
            do i = 1, 7
                u(i, j) = sin(0.7_dp * (i - 1) + (j - 1)) + 0.4_dp
                v(i, j) = cos((i - 1) - 0.5_dp * (j - 1)) - 0.3_dp
            end do
        end do
        do j = 1, 5
            do i = 1, 7
                ie = modulo(i, 7) + 1
                iw = modulo(i - 2, 7) + 1
                jn = modulo(j, 5) + 1
                js = modulo(j - 2, 5) + 1
                ue = (u(i, j) + u(ie, j)) / 2
                uw = (u(iw, j) + u(i, j)) / 2
                vn = (v(i, j) + v(i, jn)) / 2
                vs = (v(i, js) + v(i, j)) / 2
                corner = (u(i, js) + u(i, j)) * (v(iw, j) + v(i, j)) / 4
                north = (u(i, j) + u(i, jn)) * (v(iw, jn) + v(i, jn)) / 4
                east = (u(ie, js) + u(ie, j)) * (v(i, j) + v(ie, j)) / 4
                ehu(i, j) = (uw**2 - ue**2) / grid%dx + (corner - north) / grid%dy
                ehv(i, j) = (corner - east) / grid%dx + (vs**2 - vn**2) / grid%dy
            end do
        end do
        call convective_terms(u, v, grid, hu, hv, stat)
        call check(maxval(abs(hu - ehu)) <= 8 * epsilon(1.0_dp) * maxval(abs(ehu)) .and. &
                   maxval(abs(hv - ehv)) <= 8 * epsilon(1.0_dp) * maxval(abs(ehv)), &
                   'estencil escalar independente (8 eps)')
    end subroutine test_estencil_escalar_independente

    !> A soma periódica das diferenças de fluxo é nula (arredondamento).
    subroutine test_conservacao_global()
        type(grid_type) :: grid
        real(dp), dimension(32, 24) :: u, v, hu, hv
        real(dp) :: scale
        integer :: stat, i, j

        call create_grid(2.0_dp, 1.5_dp, 32, 24, grid, stat)
        do j = 1, 24
            do i = 1, 32
                u(i, j) = 1.0_dp + sin(2 * PI * grid%x_primary(i) / 2.0_dp) &
                          * cos(2 * PI * grid%y_secondary(j) / 1.5_dp)
                v(i, j) = 0.5_dp * cos(4 * PI * grid%x_secondary(i) / 2.0_dp)
            end do
        end do
        call convective_terms(u, v, grid, hu, hv, stat)
        scale = maxval(abs(hu))
        call check(abs(sum(hu)) <= 64 * epsilon(1.0_dp) * size(hu) * scale .and. &
                   abs(sum(hv)) <= 64 * epsilon(1.0_dp) * size(hv) * max(maxval(abs(hv)), scale), &
                   'conservacao global de Hu e Hv')
    end subroutine test_conservacao_global

    subroutine test_adams_bashforth()
        real(dp), dimension(2, 3) :: atual, anterior, result, wrong(3, 2)
        integer :: stat

        atual = 3.0_dp
        anterior = 1.0_dp
        call adams_bashforth(atual, result, stat)
        call check(stat == AB2_OK .and. same_bits(result, atual), 'AB2 sem historico: copia')
        call adams_bashforth(atual, result, stat, anterior)
        call check(same_bits(result, 4.0_dp + 0 * atual), 'AB2: 3/2*3 - 1/2*1 = 4')
        call adams_bashforth(atual, result, stat, atual)
        call check(same_bits(result, atual), 'AB2 de campo constante no tempo')
        wrong = 0.0_dp
        call adams_bashforth(atual, result, stat, wrong)
        call check(stat == AB2_ERR_DIMENSION, 'AB2 com formas diferentes')
        anterior(1, 1) = ieee_value(anterior(1, 1), ieee_quiet_nan)
        call adams_bashforth(atual, result, stat, anterior)
        call check(stat == AB2_ERR_NONFINITE, 'AB2 com NaN')
    end subroutine test_adams_bashforth

    subroutine test_preditor_casos_exatos()
        type(grid_type) :: grid
        real(dp), dimension(8, 6) :: zero, u, v, us, vs, hu, hv, hu_old, hv_old
        real(dp), parameter :: DT = 0.05_dp, RE = 100.0_dp
        integer :: stat

        call create_grid(2.0_dp, 1.5_dp, 8, 6, grid, stat)
        zero = 0.0_dp
        call predictor(zero, zero, zero + 2, grid, DT, RE, us, vs, hu, hv, stat)
        call check(stat == PREDICTOR_OK .and. same_bits(us, zero) .and. same_bits(vs, zero) &
                   .and. same_bits(hu, zero), 'velocidades nulas e pressao constante')
        u = 1.25_dp
        v = -0.75_dp
        call predictor(u, v, zero, grid, DT, RE, us, vs, hu, hv, stat, zero, zero)
        call check(same_bits(us, u) .and. same_bits(vs, v), 'velocidades uniformes preservadas')
        ! Com u = v = p = 0, o RHS vem só da metade negativa do histórico.
        hu_old = 2.0_dp
        hv_old = -4.0_dp
        call predictor(zero, zero, zero, grid, DT, RE, us, vs, hu, hv, stat, hu_old, hv_old)
        call check(maxval(abs(us + DT)) <= 1.0e-15_dp .and. maxval(abs(vs - 2 * DT)) <= 1.0e-15_dp, &
                   'AB2 aplicado ao historico')
    end subroutine test_preditor_casos_exatos

    !> p = sin(k x_p): u* = -dt G p / (1 - dt lambda / (2 Re)).
    subroutine test_gradiente_de_pressao_nas_faces()
        type(grid_type) :: grid
        type(adi_type) :: adi
        real(dp), dimension(8, 6) :: zero, p, us, vs, hu, hv, expected
        real(dp), parameter :: DT = 0.05_dp, RE = 100.0_dp
        real(dp) :: wave, eigenvalue, gx
        integer :: stat, i

        call create_grid(2.0_dp, 1.5_dp, 8, 6, grid, stat)
        call prepare_adi(grid, DT, 1.0_dp / RE, adi, stat)
        zero = 0.0_dp
        wave = 2 * PI / grid%lx
        eigenvalue = -4 * sin(PI / grid%nx)**2 / grid%dx**2
        do i = 1, 8
            p(i, :) = sin(wave * grid%x_secondary(i))
            gx = (sin(wave * grid%x_secondary(i)) - sin(wave * (grid%x_secondary(i) - grid%dx))) &
                 / grid%dx
            expected(i, :) = -DT * gx / (1 - DT * eigenvalue / (2 * RE))
        end do
        call predictor(zero, zero, p, grid, DT, RE, us, vs, hu, hv, stat, prepared=adi)
        call check(stat == PREDICTOR_OK .and. maxval(abs(us - expected)) <= 1.0e-14_dp &
                   .and. maxval(abs(vs)) <= 1.0e-15_dp, 'gradiente de pressao contra autovalor')
    end subroutine test_gradiente_de_pressao_nas_faces

    subroutine test_preditor_invalido()
        type(grid_type) :: grid
        type(adi_type) :: adi
        real(dp), dimension(8, 6) :: zero, us, vs, hu, hv
        integer :: stat

        call create_grid(2.0_dp, 1.5_dp, 8, 6, grid, stat)
        zero = 0.0_dp
        call predictor(zero, zero, zero, grid, 0.05_dp, 100.0_dp, us, vs, hu, hv, stat, &
                       hu_anterior=zero)
        call check(stat == PREDICTOR_ERR_HISTORY, 'apenas um historico')
        call predictor(zero, zero, zero, grid, -0.05_dp, 100.0_dp, us, vs, hu, hv, stat)
        call check(stat == PREDICTOR_ERR_PARAMETER, 'dt negativo')
        call prepare_adi(grid, 0.05_dp, 1.0_dp / 10.0_dp, adi, stat)
        call predictor(zero, zero, zero, grid, 0.05_dp, 100.0_dp, us, vs, hu, hv, stat, &
                       prepared=adi)
        call check(stat == PREDICTOR_ERR_PREPARED, 'ADI preparado com outro Re')
    end subroutine test_preditor_invalido

end program test_predictor
