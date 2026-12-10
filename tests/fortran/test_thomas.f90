! Testes nativos do Thomas convencional (microetapa 10.3).
!
! Reproduz os casos de tests/test_thomas.py e acrescenta um sistema maior,
! não simétrico. As tolerâncias são as do Python (1e-12 em norma L2). O
! resíduo é calculado com as diagonais originais, sem matriz densa.
program test_thomas
    use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan, ieee_positive_inf
    use precision_mod, only: dp, int64
    use linear_solvers_mod
    implicit none

    real(dp), parameter :: TOL = 1.0e-12_dp
    integer :: failures

    failures = 0
    call test_uma_equacao()
    call test_rhs_complexo_com_pivo_subnormal()
    call test_rhs_complexo_direto_e_preparado()
    call test_sistema_nao_simetrico_maior()
    call test_preparacao_e_resolucao_invalidas()
    call test_dimensoes_incompativeis()
    call test_pivos_nulos()
    call test_pivo_relativo_a_escala_do_sistema()
    call test_entradas_nao_finitas()
    call test_preparacao_falha_nao_utilizavel()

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

    !> Resíduo r = A x - d com as diagonais originais (a(n-1), b(n), c(n-1)).
    function residual_real(a, b, c, x, d) result(r)
        real(dp), intent(in) :: a(:), b(:), c(:), x(:), d(:)
        real(dp) :: r(size(b))
        integer :: i, n

        n = size(b)
        r = b * x - d
        do i = 2, n
            r(i) = r(i) + a(i - 1) * x(i - 1)
        end do
        do i = 1, n - 1
            r(i) = r(i) + c(i) * x(i + 1)
        end do
    end function residual_real

    function residual_complex(a, b, c, x, d) result(r)
        real(dp), intent(in) :: a(:), b(:), c(:)
        complex(dp), intent(in) :: x(:), d(:)
        complex(dp) :: r(size(b))
        integer :: i, n

        n = size(b)
        r = b * x - d
        do i = 2, n
            r(i) = r(i) + a(i - 1) * x(i - 1)
        end do
        do i = 1, n - 1
            r(i) = r(i) + c(i) * x(i + 1)
        end do
    end function residual_complex

    !> d = A x para construir sistemas com solução conhecida.
    function apply_complex(a, b, c, x) result(d)
        real(dp), intent(in) :: a(:), b(:), c(:)
        complex(dp), intent(in) :: x(:)
        complex(dp) :: d(size(b))
        complex(dp) :: zero(size(b))

        zero = (0.0_dp, 0.0_dp)
        d = residual_complex(a, b, c, x, zero)
    end function apply_complex

    subroutine test_uma_equacao()
        real(dp) :: x(1)
        real(dp) :: empty(0)
        integer :: stat

        call thomas(empty, [2.0_dp], empty, [6.0_dp], x, stat)
        call check(stat == THOMAS_OK .and. abs(x(1) - 3.0_dp) <= TOL, 'uma equacao')
    end subroutine test_uma_equacao

    subroutine test_rhs_complexo_com_pivo_subnormal()
        real(dp), parameter :: pivo = 1.0e-310_dp
        real(dp) :: empty(0)
        complex(dp) :: rhs(1), x(1)
        type(tridiagonal_factors) :: prepared
        integer :: stat, stat_prep

        rhs = cmplx(1.0e-310_dp, 2.0e-310_dp, kind=dp)
        call thomas(empty, [pivo], empty, rhs, x, stat)
        call check(stat == THOMAS_OK .and. abs(x(1) - (1.0_dp, 2.0_dp)) <= TOL, &
                   'rhs complexo com pivo subnormal (direto)')
        call prepare_thomas(empty, [pivo], empty, prepared, stat_prep)
        call solve_thomas(prepared, rhs, x, stat)
        call check(stat_prep == THOMAS_OK .and. stat == THOMAS_OK &
                   .and. abs(x(1) - (1.0_dp, 2.0_dp)) <= TOL, &
                   'rhs complexo com pivo subnormal (preparado)')
    end subroutine test_rhs_complexo_com_pivo_subnormal

    subroutine test_rhs_complexo_direto_e_preparado()
        real(dp) :: a(2), b(3), c(2), a0(2), b0(3), c0(2)
        complex(dp) :: solucoes(3, 2), rhs(3), rhs0(3), x(3)
        type(tridiagonal_factors) :: prepared
        integer :: stat, k
        real(dp) :: erro

        a = [-1.0_dp, -0.75_dp]
        b = [4.0_dp, 5.0_dp, 6.0_dp]
        c = [-0.5_dp, -0.25_dp]
        a0 = a; b0 = b; c0 = c
        solucoes(:, 1) = [(1.0_dp, 2.0_dp), (-2.0_dp, 0.5_dp), (3.0_dp, -1.0_dp)]
        solucoes(:, 2) = [(0.5_dp, -1.0_dp), (1.0_dp, 3.0_dp), (-2.0_dp, 2.0_dp)]

        rhs = apply_complex(a, b, c, solucoes(:, 1))
        call thomas(a, b, c, rhs, x, stat)
        call check(stat == THOMAS_OK .and. norm_c(x - solucoes(:, 1)) <= TOL, &
                   'rhs complexo direto')

        call prepare_thomas(a, b, c, prepared, stat)
        call check(stat == THOMAS_OK .and. same_bits(a, a0) .and. same_bits(b, b0) &
                   .and. same_bits(c, c0), 'diagonais preservadas na preparacao')
        do k = 1, 2
            rhs = apply_complex(a0, b0, c0, solucoes(:, k))
            rhs0 = rhs
            call solve_thomas(prepared, rhs, x, stat)
            erro = norm_c(x - solucoes(:, k))
            call check(stat == THOMAS_OK .and. erro <= TOL &
                       .and. erro / norm_c(solucoes(:, k)) <= TOL &
                       .and. norm_c(residual_complex(a0, b0, c0, x, rhs)) <= TOL &
                       .and. same_bits_c(rhs, rhs0), 'rhs complexo preparado e reutilizado')
        end do
    end subroutine test_rhs_complexo_direto_e_preparado

    !> Sistema 50x50 não simétrico e diagonalmente dominante, real e complexo.
    subroutine test_sistema_nao_simetrico_maior()
        integer, parameter :: n = 50
        real(dp) :: a(n - 1), b(n), c(n - 1), x_exato(n), d(n), x(n)
        complex(dp) :: z_exato(n), dz(n), z(n)
        integer :: i, stat

        do i = 1, n - 1
            a(i) = -1.0_dp - 0.01_dp * i
            c(i) = 0.5_dp + 0.02_dp * i
        end do
        do i = 1, n
            b(i) = 4.0_dp + 0.1_dp * i
            x_exato(i) = sin(0.3_dp * i) + 0.1_dp * i
            z_exato(i) = cmplx(x_exato(i), cos(0.2_dp * i), kind=dp)
        end do
        d = residual_real(a, b, c, x_exato, [(0.0_dp, i = 1, n)])
        call thomas(a, b, c, d, x, stat)
        call check(stat == THOMAS_OK .and. norm2(x - x_exato) / norm2(x_exato) <= TOL &
                   .and. norm2(residual_real(a, b, c, x, d)) <= TOL * norm2(d), &
                   'sistema real 50x50 nao simetrico')
        dz = apply_complex(a, b, c, z_exato)
        call thomas(a, b, c, dz, z, stat)
        call check(stat == THOMAS_OK .and. norm_c(z - z_exato) / norm_c(z_exato) <= TOL &
                   .and. norm_c(residual_complex(a, b, c, z, dz)) <= TOL * norm_c(dz), &
                   'sistema complexo 50x50 nao simetrico')
    end subroutine test_sistema_nao_simetrico_maior

    subroutine test_preparacao_e_resolucao_invalidas()
        real(dp) :: empty(0), x1(1), x2(2)
        complex(dp) :: z2(2)
        type(tridiagonal_factors) :: prepared, ok_prepared
        integer :: stat

        call prepare_thomas(empty, empty, empty, prepared, stat)
        call check(stat == THOMAS_ERR_DIMENSION, 'preparacao sem equacoes')
        call prepare_thomas(empty, [4.0_dp, 3.0_dp], [1.0_dp], prepared, stat)
        call check(stat == THOMAS_ERR_DIMENSION, 'preparacao com dimensoes incompativeis')
        call prepare_thomas(empty, [inf()], empty, prepared, stat)
        call check(stat == THOMAS_ERR_NONFINITE, 'preparacao nao finita')

        call prepare_thomas([1.0_dp], [4.0_dp, 3.0_dp], [1.0_dp], ok_prepared, stat)
        call solve_thomas(ok_prepared, [1.0_dp], x1, stat)
        call check(stat == THOMAS_ERR_DIMENSION, 'resolucao com rhs de tamanho errado')
        call solve_thomas(ok_prepared, [1.0_dp, 2.0_dp], x1, stat)
        call check(stat == THOMAS_ERR_DIMENSION, 'resolucao com saida de tamanho errado')
        call solve_thomas(ok_prepared, [cmplx(1.0_dp, 2.0_dp, kind=dp), &
                                        cmplx(3.0_dp, nan(), kind=dp)], z2, stat)
        call check(stat == THOMAS_ERR_NONFINITE, 'rhs complexo com parte imaginaria NaN')
        call thomas([1.0_dp], [4.0_dp, 3.0_dp], [1.0_dp], &
                    [cmplx(1.0_dp, 2.0_dp, kind=dp), cmplx(3.0_dp, inf(), kind=dp)], z2, stat)
        call check(stat == THOMAS_ERR_NONFINITE, 'rhs complexo com parte imaginaria infinita')
        call solve_thomas(ok_prepared, [1.0_dp, 2.0_dp], x2, stat)
        call check(stat == THOMAS_OK, 'preparacao valida continua utilizavel')
    end subroutine test_preparacao_e_resolucao_invalidas

    subroutine test_dimensoes_incompativeis()
        real(dp) :: x(2)
        integer :: stat

        call thomas([1.0_dp, 1.0_dp], [2.0_dp, 2.0_dp], [1.0_dp], [3.0_dp, 3.0_dp], x, stat)
        call check(stat == THOMAS_ERR_DIMENSION, 'dimensoes incompativeis')
    end subroutine test_dimensoes_incompativeis

    subroutine test_pivos_nulos()
        real(dp) :: x2(2), x3(3)
        integer :: stat

        call thomas([1.0_dp], [0.0_dp, 2.0_dp], [1.0_dp], [1.0_dp, 1.0_dp], x2, stat)
        call check(stat == THOMAS_ERR_PIVOT, 'pivo inicial nulo')
        call thomas([1.0_dp, 1.0_dp], [1.0_dp, 1.0_dp, 2.0_dp], [1.0_dp, 1.0_dp], &
                    [1.0_dp, 1.0_dp, 1.0_dp], x3, stat)
        call check(stat == THOMAS_ERR_PIVOT, 'pivo intermediario nulo')
        call thomas([1.0_dp], [1.0_dp, 1.0_dp], [1.0_dp], [1.0_dp, 1.0_dp], x2, stat)
        call check(stat == THOMAS_ERR_PIVOT, 'pivo final nulo')
    end subroutine test_pivos_nulos

    subroutine test_pivo_relativo_a_escala_do_sistema()
        real(dp) :: empty(0), x1(1), x2(2), scale
        real(dp), parameter :: scales(3) = [1.0e-200_dp, 1.0e-13_dp, 1.0e200_dp]
        integer :: stat, k

        call thomas(empty, [1.0e-13_dp], empty, [1.0e-13_dp], x1, stat)
        call check(stat == THOMAS_OK .and. abs(x1(1) - 1.0_dp) <= TOL, 'pivo pequeno isolado')
        do k = 1, 3
            scale = scales(k)
            call thomas([-scale], [4 * scale, 3 * scale], [-scale], [6 * scale, -7 * scale], x2, stat)
            call check(stat == THOMAS_OK .and. maxval(abs(x2 - [1.0_dp, -2.0_dp])) <= TOL, &
                       'pivo relativo a escala do sistema')
        end do
        call thomas([1.0_dp], [1.0e-14_dp, 2.0_dp], [1.0_dp], [1.0_dp, 2.0_dp], x2, stat)
        call check(stat == THOMAS_ERR_PIVOT, 'pivo pequeno para a escala da linha')
    end subroutine test_pivo_relativo_a_escala_do_sistema

    subroutine test_entradas_nao_finitas()
        real(dp) :: a(1), b(2), c(1), d(2), x(2)
        integer :: stat, k

        do k = 1, 4
            a = [-1.0_dp]; b = [4.0_dp, 3.0_dp]; c = [-1.0_dp]; d = [1.0_dp, 2.0_dp]
            select case (k)
            case (1); a(1) = nan()
            case (2); b(1) = nan()
            case (3); c(1) = nan()
            case (4); d(1) = nan()
            end select
            call thomas(a, b, c, d, x, stat)
            call check(stat == THOMAS_ERR_NONFINITE, 'entrada nao finita')
        end do
    end subroutine test_entradas_nao_finitas

    subroutine test_preparacao_falha_nao_utilizavel()
        type(tridiagonal_factors) :: prepared
        real(dp) :: x(2)
        integer :: stat

        call prepare_thomas([1.0_dp], [0.0_dp, 2.0_dp], [1.0_dp], prepared, stat)
        call check(stat == THOMAS_ERR_PIVOT, 'preparacao com pivo nulo')
        call solve_thomas(prepared, [1.0_dp, 1.0_dp], x, stat)
        call check(stat == THOMAS_ERR_DIMENSION, 'preparacao falha rejeitada na resolucao')
    end subroutine test_preparacao_falha_nao_utilizavel

    !> Igualdade exata dos bits: verifica que a entrada não foi alterada.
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

end program test_thomas
