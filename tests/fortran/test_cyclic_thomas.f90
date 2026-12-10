! Testes nativos do Thomas periódico (microetapa 10.3).
!
! Reproduz os casos de tests/test_cyclic_thomas.py e acrescenta sistemas
! maiores, inclusive o formato do ADI (-beta, 1 + 2 beta, -beta). Tolerâncias
! do Python (1e-12). O resíduo usa as diagonais originais e os cantos
! a(1) = M(1,n) e c(n) = M(n,1), sem matriz densa.
program test_cyclic_thomas
    use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan, ieee_positive_inf
    use precision_mod, only: dp, int64
    use linear_solvers_mod
    implicit none

    real(dp), parameter :: TOL = 1.0e-12_dp
    integer :: failures

    failures = 0
    call test_lote_complexo_com_coeficientes_subnormais()
    call test_solucao_conhecida_e_residuo()
    call test_tres_equacoes_com_cantos_diferentes()
    call test_rhs_complexo_direto_preparado_e_em_lote()
    call test_parte_imaginaria_nao_finita()
    call test_preparacao_reutilizada_com_dois_lados_direitos()
    call test_dimensoes_invalidas()
    call test_denominador_nulo()
    call test_pivo_nulo_na_matriz_auxiliar()
    call test_lote_em_escala_pequena_com_cantos_distintos()
    call test_dados_nao_finitos_e_lote_invalido()
    call test_sistemas_maiores()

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

    !> (M x)_i com as três diagonais e os cantos periódicos.
    function apply_real(a, b, c, x) result(y)
        real(dp), intent(in) :: a(:), b(:), c(:), x(:)
        real(dp) :: y(size(b))
        integer :: i, n

        n = size(b)
        y = b * x
        do i = 2, n
            y(i) = y(i) + a(i) * x(i - 1)
        end do
        do i = 1, n - 1
            y(i) = y(i) + c(i) * x(i + 1)
        end do
        y(1) = y(1) + a(1) * x(n)
        y(n) = y(n) + c(n) * x(1)
    end function apply_real

    function apply_complex(a, b, c, x) result(y)
        real(dp), intent(in) :: a(:), b(:), c(:)
        complex(dp), intent(in) :: x(:)
        complex(dp) :: y(size(b))

        y = cmplx(apply_real(a, b, c, real(x, dp)), apply_real(a, b, c, aimag(x)), kind=dp)
    end function apply_complex

    subroutine test_lote_complexo_com_coeficientes_subnormais()
        real(dp), parameter :: escala = 1.0e-310_dp
        real(dp) :: vizinhos(3), diagonal(3), um(3)
        complex(dp) :: esperado(3, 2), rhs(3, 2), x(3, 2)
        type(cyclic_factors) :: prepared
        integer :: stat, j

        vizinhos = -escala
        diagonal = 4 * escala
        um = 1.0_dp
        esperado(:, 1) = [(1.0_dp, 2.0_dp), (-2.0_dp, 1.0_dp), (2.0_dp, 4.0_dp)]
        esperado(:, 2) = [(2.0_dp, -1.0_dp), (0.0_dp, 3.0_dp), (0.5_dp, -1.0_dp)]
        do j = 1, 2
            ! Matriz -1 fora da diagonal e 4 na diagonal, depois escalada, como no Python.
            rhs(:, j) = escala * apply_complex(-um, 4 * um, -um, esperado(:, j))
        end do
        call prepare_cyclic_thomas(vizinhos, diagonal, vizinhos, prepared, stat)
        call solve_cyclic_thomas_batch(prepared, rhs, x, stat)
        call check(stat == THOMAS_OK .and. maxval(abs(x - esperado)) <= TOL, &
                   'lote complexo com coeficientes subnormais')
    end subroutine test_lote_complexo_com_coeficientes_subnormais

    subroutine test_solucao_conhecida_e_residuo()
        real(dp) :: a(4), b(4), c(4), x_real(4), d(4), x(4)
        integer :: stat

        a = -1.0_dp; b = 4.0_dp; c = -1.0_dp
        x_real = [1.0_dp, 2.0_dp, 3.0_dp, 4.0_dp]
        d = apply_real(a, b, c, x_real)
        call cyclic_thomas(a, b, c, d, x, stat)
        call check(stat == THOMAS_OK .and. norm2(x - x_real) <= TOL &
                   .and. norm2(x - x_real) / norm2(x_real) <= TOL &
                   .and. norm2(apply_real(a, b, c, x) - d) <= TOL, &
                   'solucao conhecida e residuo (n = 4)')
    end subroutine test_solucao_conhecida_e_residuo

    subroutine test_tres_equacoes_com_cantos_diferentes()
        real(dp) :: a(3), b(3), c(3), x_real(3), x(3)
        integer :: stat

        ! n = 3: os cantos a(1) e c(3) ocupam M(1,3) e M(3,1), vizinhos das diagonais.
        a = [-0.25_dp, -1.0_dp, -1.0_dp]
        b = 4.0_dp
        c = [-1.0_dp, -1.0_dp, -0.5_dp]
        x_real = [1.0_dp, 2.0_dp, 3.0_dp]
        call cyclic_thomas(a, b, c, apply_real(a, b, c, x_real), x, stat)
        call check(stat == THOMAS_OK .and. maxval(abs(x - x_real)) <= TOL, &
                   'tres equacoes com cantos diferentes')
    end subroutine test_tres_equacoes_com_cantos_diferentes

    subroutine test_rhs_complexo_direto_preparado_e_em_lote()
        real(dp) :: a(3), b(3), c(3), z0(3)
        complex(dp) :: esperado(3, 2), rhs(3, 2), rhs0(3, 2), direto(3, 2), individual(3, 2), lote(3, 2)
        type(cyclic_factors) :: prepared
        integer :: stat, stat_all, j
        logical :: ok

        a = [-0.25_dp, -1.0_dp, -0.75_dp]
        b = [4.0_dp, 5.0_dp, 6.0_dp]
        c = [-0.5_dp, -0.25_dp, -1.0_dp]
        esperado(:, 1) = [(1.0_dp, 2.0_dp), (2.0_dp, -1.0_dp), (3.0_dp, 0.5_dp)]
        esperado(:, 2) = [(-2.0_dp, 1.0_dp), (0.5_dp, 2.0_dp), (4.0_dp, -3.0_dp)]
        do j = 1, 2
            rhs(:, j) = apply_complex(a, b, c, esperado(:, j))
        end do
        rhs0 = rhs
        call prepare_cyclic_thomas(a, b, c, prepared, stat)
        z0 = prepared%z
        stat_all = stat
        do j = 1, 2
            call cyclic_thomas(a, b, c, rhs(:, j), direto(:, j), stat)
            stat_all = max(stat_all, stat)
            call solve_cyclic_thomas(prepared, rhs(:, j), individual(:, j), stat)
            stat_all = max(stat_all, stat)
        end do
        call solve_cyclic_thomas_batch(prepared, rhs, lote, stat)
        stat_all = max(stat_all, stat)
        ok = stat_all == THOMAS_OK
        do j = 1, 2
            ok = ok .and. norm_c(direto(:, j) - esperado(:, j)) <= TOL &
                    .and. norm_c(individual(:, j) - esperado(:, j)) <= TOL &
                    .and. norm_c(lote(:, j) - esperado(:, j)) / norm_c(esperado(:, j)) <= TOL &
                    .and. norm_c(apply_complex(a, b, c, lote(:, j)) - rhs(:, j)) <= TOL
        end do
        call check(ok, 'rhs complexo direto, preparado e em lote')
        call check(same_bits_c(reshape(rhs, [6]), reshape(rhs0, [6])) &
                   .and. same_bits(prepared%z, z0), 'rhs e preparacao preservados')
    end subroutine test_rhs_complexo_direto_preparado_e_em_lote

    subroutine test_parte_imaginaria_nao_finita()
        real(dp) :: a(3), b(3)
        complex(dp) :: rhs(3), x(3), xb(3, 1)
        type(cyclic_factors) :: prepared
        real(dp) :: invalidos(2)
        integer :: stat, k

        a = -1.0_dp; b = 4.0_dp
        invalidos = [nan(), inf()]
        call prepare_cyclic_thomas(a, b, a, prepared, stat)
        do k = 1, 2
            rhs = [(1.0_dp, 2.0_dp), cmplx(2.0_dp, invalidos(k), kind=dp), (3.0_dp, -1.0_dp)]
            call cyclic_thomas(a, b, a, rhs, x, stat)
            call check(stat == THOMAS_ERR_NONFINITE, 'parte imaginaria nao finita (direto)')
            call solve_cyclic_thomas(prepared, rhs, x, stat)
            call check(stat == THOMAS_ERR_NONFINITE, 'parte imaginaria nao finita (preparado)')
            call solve_cyclic_thomas_batch(prepared, reshape(rhs, [3, 1]), xb, stat)
            call check(stat == THOMAS_ERR_NONFINITE, 'parte imaginaria nao finita (lote)')
        end do
    end subroutine test_parte_imaginaria_nao_finita

    subroutine test_preparacao_reutilizada_com_dois_lados_direitos()
        real(dp) :: a(3), b(3), c(3), a0(3), b0(3), c0(3), x_real(3, 2), d(3), d0(3), x(3)
        type(cyclic_factors) :: prepared
        integer :: stat, k
        real(dp) :: erro

        a = [-0.25_dp, -1.0_dp, -0.75_dp]
        b = [4.0_dp, 5.0_dp, 6.0_dp]
        c = [-0.5_dp, -0.25_dp, -1.0_dp]
        a0 = a; b0 = b; c0 = c
        x_real(:, 1) = [1.0_dp, 2.0_dp, 3.0_dp]
        x_real(:, 2) = [-2.0_dp, 0.5_dp, 4.0_dp]
        call prepare_cyclic_thomas(a, b, c, prepared, stat)
        call check(stat == THOMAS_OK .and. same_bits(a, a0) .and. same_bits(b, b0) &
                   .and. same_bits(c, c0), 'diagonais preservadas na preparacao')
        do k = 1, 2
            d = apply_real(a0, b0, c0, x_real(:, k))
            d0 = d
            call solve_cyclic_thomas(prepared, d, x, stat)
            erro = norm2(x - x_real(:, k))
            call check(stat == THOMAS_OK .and. erro <= TOL &
                       .and. erro / norm2(x_real(:, k)) <= TOL &
                       .and. norm2(apply_real(a0, b0, c0, x) - d0) <= TOL &
                       .and. same_bits(d, d0), 'preparacao reutilizada')
        end do
    end subroutine test_preparacao_reutilizada_com_dois_lados_direitos

    subroutine test_dimensoes_invalidas()
        real(dp) :: x2(2), x3(3)
        type(cyclic_factors) :: prepared, ok_prepared
        integer :: stat

        call prepare_cyclic_thomas([-1.0_dp, -1.0_dp, -1.0_dp], [4.0_dp, 4.0_dp, 4.0_dp], &
                                   [-1.0_dp, -1.0_dp], prepared, stat)
        call check(stat == THOMAS_ERR_DIMENSION, 'preparacao com dimensoes incompativeis')
        call prepare_cyclic_thomas([-1.0_dp, -1.0_dp, -1.0_dp], [4.0_dp, 4.0_dp, 4.0_dp], &
                                   [-1.0_dp, -1.0_dp, -1.0_dp], ok_prepared, stat)
        call solve_cyclic_thomas(ok_prepared, [1.0_dp, 2.0_dp], x2, stat)
        call check(stat == THOMAS_ERR_DIMENSION, 'resolucao com rhs de tamanho errado')
        call cyclic_thomas([1.0_dp, 1.0_dp], [2.0_dp, 2.0_dp], [1.0_dp, 1.0_dp], &
                           [3.0_dp, 3.0_dp], x2, stat)
        call check(stat == THOMAS_ERR_DIMENSION, 'dimensao minima (n < 3)')
        call cyclic_thomas([-1.0_dp, -1.0_dp], [4.0_dp, 4.0_dp, 4.0_dp], [-1.0_dp, -1.0_dp, -1.0_dp], &
                           [1.0_dp, 1.0_dp, 1.0_dp], x3, stat)
        call check(stat == THOMAS_ERR_DIMENSION, 'dimensoes incompativeis')
        call solve_cyclic_thomas(prepared, [1.0_dp, 1.0_dp, 1.0_dp], x3, stat)
        call check(stat == THOMAS_ERR_DIMENSION, 'preparacao falha rejeitada na resolucao')
    end subroutine test_dimensoes_invalidas

    subroutine test_denominador_nulo()
        real(dp) :: x(3)
        type(cyclic_factors) :: prepared
        integer :: stat

        call cyclic_thomas([-1.0_dp, -1.0_dp, -1.0_dp], [2.0_dp, 2.0_dp, 2.0_dp], &
                           [-1.0_dp, -1.0_dp, -1.0_dp], [0.0_dp, 0.0_dp, 0.0_dp], x, stat)
        call check(stat == THOMAS_ERR_DENOMINATOR, 'denominador nulo')
        call prepare_cyclic_thomas([-1.0_dp, -1.0_dp, -1.0_dp], [2.0_dp, 2.0_dp, 2.0_dp], &
                                   [-1.0_dp, -1.0_dp, -1.0_dp], prepared, stat)
        call solve_cyclic_thomas(prepared, [1.0_dp, 0.0_dp, -1.0_dp], x, stat)
        call check(stat == THOMAS_ERR_DIMENSION, 'preparacao com denominador nulo rejeitada')
    end subroutine test_denominador_nulo

    subroutine test_pivo_nulo_na_matriz_auxiliar()
        real(dp) :: x(3)
        integer :: stat

        call cyclic_thomas([4.0_dp, -1.0_dp, -1.0_dp], [4.0_dp, 4.0_dp, 4.0_dp], &
                           [-1.0_dp, -1.0_dp, -1.0_dp], [1.0_dp, 1.0_dp, 1.0_dp], x, stat)
        call check(stat == THOMAS_ERR_PIVOT, 'pivo nulo na matriz auxiliar')
    end subroutine test_pivo_nulo_na_matriz_auxiliar

    subroutine test_lote_em_escala_pequena_com_cantos_distintos()
        real(dp), parameter :: scale = 1.0e-160_dp
        real(dp) :: a(3), b(3), c(3), expected(3, 2), rhs(3, 2), rhs0(3, 2), x(3, 2)
        type(cyclic_factors) :: prepared
        integer :: stat, j

        a = scale * [-0.25_dp, -1.0_dp, -0.75_dp]
        b = scale * [4.0_dp, 5.0_dp, 6.0_dp]
        c = scale * [-0.5_dp, -0.25_dp, -1.0_dp]
        expected(:, 1) = [1.0_dp, 2.0_dp, 3.0_dp]
        expected(:, 2) = [-2.0_dp, 0.5_dp, 4.0_dp]
        do j = 1, 2
            rhs(:, j) = apply_real(a, b, c, expected(:, j))
        end do
        rhs0 = rhs
        call prepare_cyclic_thomas(a, b, c, prepared, stat)
        call solve_cyclic_thomas_batch(prepared, rhs, x, stat)
        call check(stat == THOMAS_OK .and. maxval(abs(x - expected)) <= TOL &
                   .and. same_bits(reshape(rhs, [6]), reshape(rhs0, [6])), &
                   'lote em escala pequena com cantos distintos')
    end subroutine test_lote_em_escala_pequena_com_cantos_distintos

    subroutine test_dados_nao_finitos_e_lote_invalido()
        real(dp) :: a(3), b(3), x(3), empty_rhs(3, 0), empty_x(3, 0), xb(3, 1)
        type(cyclic_factors) :: prepared, bad
        integer :: stat

        a = -1.0_dp; b = 4.0_dp
        call prepare_cyclic_thomas(a, b, [-1.0_dp, -1.0_dp, inf()], bad, stat)
        call check(stat == THOMAS_ERR_NONFINITE, 'diagonal nao finita')
        call cyclic_thomas(a, b, a, [0.0_dp, nan(), 0.0_dp], x, stat)
        call check(stat == THOMAS_ERR_NONFINITE, 'rhs nao finito (direto)')
        call prepare_cyclic_thomas(a, b, a, prepared, stat)
        call solve_cyclic_thomas(prepared, [0.0_dp, nan(), 0.0_dp], x, stat)
        call check(stat == THOMAS_ERR_NONFINITE, 'rhs nao finito (preparado)')
        call solve_cyclic_thomas_batch(prepared, reshape([0.0_dp, nan(), 0.0_dp], [3, 1]), xb, stat)
        call check(stat == THOMAS_ERR_NONFINITE, 'rhs nao finito (lote)')
        call solve_cyclic_thomas_batch(prepared, empty_rhs, empty_x, stat)
        call check(stat == THOMAS_ERR_DIMENSION, 'lote sem colunas')
    end subroutine test_dados_nao_finitos_e_lote_invalido

    !> Sistemas maiores: não simétrico (n = 37) e formato ADI (n = 64).
    subroutine test_sistemas_maiores()
        integer, parameter :: n = 37, m = 64
        real(dp) :: a(n), b(n), c(n), x_exato(n), d(n), x(n)
        real(dp) :: va(m), vb(m), xb_exato(m, 3), db(m, 3), xb(m, 3)
        complex(dp) :: z_exato(n), dz(n), z(n)
        real(dp), parameter :: beta = 0.4_dp
        type(cyclic_factors) :: prepared
        integer :: i, j, stat

        do i = 1, n
            a(i) = -1.0_dp - 0.02_dp * i
            c(i) = 0.75_dp - 0.01_dp * i
            b(i) = 4.0_dp + 0.05_dp * i
            x_exato(i) = cos(0.4_dp * i) - 0.05_dp * i
            z_exato(i) = cmplx(x_exato(i), sin(0.7_dp * i), kind=dp)
        end do
        d = apply_real(a, b, c, x_exato)
        call cyclic_thomas(a, b, c, d, x, stat)
        call check(stat == THOMAS_OK .and. norm2(x - x_exato) / norm2(x_exato) <= TOL &
                   .and. norm2(apply_real(a, b, c, x) - d) <= TOL * norm2(d), &
                   'periodico real n = 37 nao simetrico')
        dz = apply_complex(a, b, c, z_exato)
        call cyclic_thomas(a, b, c, dz, z, stat)
        call check(stat == THOMAS_OK .and. norm_c(z - z_exato) / norm_c(z_exato) <= TOL &
                   .and. norm_c(apply_complex(a, b, c, z) - dz) <= TOL * norm_c(dz), &
                   'periodico complexo n = 37 nao simetrico')

        va = -beta
        vb = 1.0_dp + 2.0_dp * beta
        do j = 1, 3
            do i = 1, m
                xb_exato(i, j) = sin(2.0_dp * acos(-1.0_dp) * j * (i - 1) / m)
            end do
            db(:, j) = apply_real(va, vb, va, xb_exato(:, j))
        end do
        call prepare_cyclic_thomas(va, vb, va, prepared, stat)
        call solve_cyclic_thomas_batch(prepared, db, xb, stat)
        call check(stat == THOMAS_OK .and. maxval(abs(xb - xb_exato)) <= TOL, &
                   'lote no formato do ADI (n = 64, 3 colunas)')
    end subroutine test_sistemas_maiores

    logical function same_bits(x, y)
        real(dp), intent(in) :: x(:), y(:)

        same_bits = all(transfer(x, [0_int64]) == transfer(y, [0_int64]))
    end function same_bits

    logical function same_bits_c(x, y)
        complex(dp), intent(in) :: x(:), y(:)

        same_bits_c = all(transfer(x, [0_int64]) == transfer(y, [0_int64]))
    end function same_bits_c

    real(dp) function norm_c(z)
        complex(dp), intent(in) :: z(:)

        norm_c = sqrt(sum(real(z, dp)**2 + aimag(z)**2))
    end function norm_c

    real(dp) function nan()
        nan = ieee_value(0.0_dp, ieee_quiet_nan)
    end function nan

    real(dp) function inf()
        inf = ieee_value(0.0_dp, ieee_positive_inf)
    end function inf

end program test_cyclic_thomas
