! Testes nativos do Poisson periódico por FFT2 e do fftpack (microetapa 10.8).
!
! Reproduz tests/test_poisson_fft.py (tolerâncias 1e-12) e verifica as
! convenções do fftpack exigidas pela 10.1: normalização zfftb(zfftf(x)) = n x
! e ordem dos modos igual à de numpy.fft (k = 0, ..., n-1), por comparação com
! a DFT direta. Inclui a soma pairwise de reductions_mod em casos exatos.
program test_poisson_fft
    use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan, ieee_positive_inf
    use precision_mod, only: dp, int64
    use grid_mod
    use operators_mod, only: laplacian
    use reductions_mod
    use poisson_fft_mod
    implicit none

    real(dp), parameter :: PI = acos(-1.0_dp)
    real(dp), parameter :: TOL = 1.0e-12_dp
    integer :: failures

    interface
        subroutine zffti(n, wsave)
            import :: dp
            integer, intent(in) :: n
            real(dp), intent(out) :: wsave(*)
        end subroutine zffti
        subroutine zfftf(n, c, wsave)
            import :: dp
            integer, intent(in) :: n
            real(dp), intent(inout) :: c(*)
            real(dp), intent(inout) :: wsave(*)
        end subroutine zfftf
        subroutine zfftb(n, c, wsave)
            import :: dp
            integer, intent(in) :: n
            real(dp), intent(inout) :: c(*)
            real(dp), intent(inout) :: wsave(*)
        end subroutine zfftb
    end interface

    failures = 0
    call test_fftpack_normalizacao_e_ordem_dos_modos()
    call test_soma_pairwise()
    call test_autovalores_periodicos_nos_dois_eixos()
    call test_parametros_de_malha_invalidos()
    call test_campos_manufaturados_em_malhas_retangulares()
    call test_comparacao_com_sistema_denso_de_media_nula()
    call test_remove_media_residual()
    call test_rejeita_media_incompativel()
    call test_autovalores_subnormais_com_solucao_representavel()
    call test_rhs_invalido()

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

    logical function same_bits(a, b)
        real(dp), intent(in) :: a, b

        same_bits = transfer(a, 0_int64) == transfer(b, 0_int64)
    end function same_bits

    !> Compara zfftf/zfftb com a DFT direta para n = 3, 4, 7, 12, 64 (fatores 2 a 7).
    subroutine test_fftpack_normalizacao_e_ordem_dos_modos()
        integer, parameter :: NS(6) = [3, 4, 7, 12, 50, 64]
        complex(dp), allocatable :: x(:), dft(:)
        real(dp), allocatable :: c(:), wsave(:)
        real(dp) :: forward_error, roundtrip_error
        integer :: k, j, t, n

        forward_error = 0.0_dp
        roundtrip_error = 0.0_dp
        do t = 1, size(NS)
            n = NS(t)
            allocate(x(n), dft(n), c(2 * n), wsave(4 * n + 15))
            do j = 1, n
                x(j) = cmplx(cos(1.3_dp * j) + 0.1_dp * j, sin(0.7_dp * j * j), dp)
            end do
            do k = 1, n
                dft(k) = sum(x * exp(cmplx(0.0_dp, -2 * PI * real((k - 1) * [(j - 1, j = 1, n)], dp) &
                                         / n, dp)))
            end do
            call zffti(n, wsave)
            c(1::2) = real(x, dp)
            c(2::2) = aimag(x)
            call zfftf(n, c, wsave)
            forward_error = max(forward_error, maxval(abs(cmplx(c(1::2), c(2::2), dp) - dft)) &
                                / maxval(abs(dft)))
            call zfftb(n, c, wsave)
            roundtrip_error = max(roundtrip_error, maxval(abs(cmplx(c(1::2), c(2::2), dp) - n * x)) &
                                  / maxval(abs(n * x)))
            deallocate(x, dft, c, wsave)
        end do
        call check(forward_error <= TOL, 'zfftf = DFT direta, modos k = 0..n-1 (n = 3 a 64)')
        call check(roundtrip_error <= TOL, 'zfftb(zfftf(x)) = n x (inversa nao normalizada)')
    end subroutine test_fftpack_normalizacao_e_ordem_dos_modos

    !> Somas exatas e soma em blocos para n > 128 e n > 8192.
    subroutine test_soma_pairwise()
        real(dp) :: a(3, 5)
        real(dp), allocatable :: big(:, :)
        integer :: i, j

        do j = 1, 5
            do i = 1, 3
                a(i, j) = real(i * 10 + j, dp)
            end do
        end do
        call check(same_bits(numpy_sum(a), sum(a)) .and. same_bits(numpy_mean(a), sum(a) / 15), &
                   'soma e media exatas em 3x5')
        allocate(big(100, 100))
        do j = 1, 100
            do i = 1, 100
                big(i, j) = real(modulo(i * 37 + j * 11, 97), dp) - 48.0_dp
            end do
        end do
        call check(same_bits(numpy_sum(big), sum(big)), 'soma exata em 100x100 (blocos de 8192)')
    end subroutine test_soma_pairwise

    subroutine test_autovalores_periodicos_nos_dois_eixos()
        type(poisson_fft_type) :: prepared
        real(dp) :: expected(7, 4)
        integer :: stat, i, j

        call prepare_poisson_fft(7, 4, 0.3_dp, 0.75_dp, prepared, stat)
        do j = 1, 4
            do i = 1, 7
                expected(i, j) = 2 * (cos(2 * PI * (i - 1) / 7) - 1) / 0.3_dp**2 &
                                 + 2 * (cos(2 * PI * (j - 1) / 4) - 1) / 0.75_dp**2
            end do
        end do
        call check(stat == POISSON_OK .and. prepared%nx == 7 .and. prepared%ny == 4, 'preparacao 7x4')
        call check(maxval(abs(prepared%eigenvalues - expected)) <= TOL, 'autovalores = 2(cos-1)/h^2')
        call check(abs(prepared%eigenvalues(1, 1)) <= 1.0e-15_dp, 'modo (0,0) nulo')
        call check(all(prepared%eigenvalues(2:, :) < 0.0_dp) .and. &
                   all(prepared%eigenvalues(1, 2:) < 0.0_dp), 'demais autovalores negativos')
    end subroutine test_autovalores_periodicos_nos_dois_eixos

    subroutine test_parametros_de_malha_invalidos()
        type(poisson_fft_type) :: prepared
        integer :: stat

        call prepare_poisson_fft(2, 4, 0.3_dp, 0.5_dp, prepared, stat)
        call check(stat == POISSON_ERR_DIMENSION, 'nx = 2')
        call prepare_poisson_fft(4, 3, 0.0_dp, 0.5_dp, prepared, stat)
        call check(stat == POISSON_ERR_SPACING, 'dx = 0')
        call prepare_poisson_fft(4, 3, ieee_value(0.0_dp, ieee_positive_inf), 0.5_dp, prepared, stat)
        call check(stat == POISSON_ERR_SPACING, 'dx infinito')
        call prepare_poisson_fft(4, 3, 1.0e-200_dp, 0.5_dp, prepared, stat)
        call check(stat == POISSON_ERR_EIGENVALUES .and. prepared%nx == 0, 'dx = 1e-200: estouro')
        call prepare_poisson_fft(4, 3, 0.3_dp, 1.0e200_dp, prepared, stat)
        call check(stat == POISSON_ERR_EIGENVALUES, 'dy = 1e200: autovalor nulo')
    end subroutine test_parametros_de_malha_invalidos

    subroutine test_campos_manufaturados_em_malhas_retangulares()
        integer, parameter :: SHAPES(2, 2) = reshape([11, 8, 8, 13], [2, 2])
        type(grid_type) :: grid
        type(poisson_fft_type) :: prepared
        real(dp), allocatable :: field(:, :), rhs(:, :), result(:, :), lap(:, :)
        real(dp), allocatable :: xm(:), ym(:)
        real(dp) :: error, residual
        integer :: stat, t, f, nx, ny, i, j
        logical :: ok

        ok = .true.
        do t = 1, 2
            nx = SHAPES(1, t)
            ny = SHAPES(2, t)
            call create_grid(2.3_dp, 1.7_dp, nx, ny, grid, stat)
            call prepare_poisson_fft(nx, ny, grid%dx, grid%dy, prepared, stat)
            allocate(field(nx, ny), rhs(nx, ny), result(nx, ny), lap(nx, ny))
            xm = sin(2 * PI * grid%x_secondary / grid%lx)
            ym = cos(2 * PI * grid%y_secondary / grid%ly)
            do f = 1, 5
                do j = 1, ny
                    do i = 1, nx
                        select case (f)
                        case (1)
                            field(i, j) = 0.0_dp
                        case (2)
                            field(i, j) = xm(i)
                        case (3)
                            field(i, j) = ym(j)
                        case (4)
                            field(i, j) = xm(i) * ym(j)
                        case default
                            field(i, j) = 2.0_dp + xm(i) + 0.5_dp * ym(j) + xm(i) * ym(j)
                        end select
                    end do
                end do
                call laplacian(field, grid, rhs, stat)
                call solve_poisson_fft(rhs, prepared, result, stat)
                error = maxval(abs(result - (field - sum(field) / size(field))))
                call laplacian(result, grid, lap, stat)
                residual = maxval(abs(lap - rhs))
                ok = ok .and. stat == POISSON_OK .and. error <= TOL .and. &
                     abs(sum(result) / size(result)) <= TOL .and. &
                     residual <= TOL * max(maxval(abs(rhs)), tiny(1.0_dp))
            end do
            deallocate(field, rhs, result, lap)
        end do
        call check(ok, 'campos manufaturados 11x8 e 8x13: solucao, media e residuo')
    end subroutine test_campos_manufaturados_em_malhas_retangulares

    !> Sistema denso 4x3 com phi(1) = 0 substituindo a primeira equação.
    subroutine test_comparacao_com_sistema_denso_de_media_nula()
        type(grid_type) :: grid
        type(poisson_fft_type) :: prepared
        real(dp) :: rhs(4, 3), result(4, 3), lap(4, 3)
        integer :: stat, i, j

        call create_grid(1.4_dp, 2.1_dp, 4, 3, grid, stat)
        call prepare_poisson_fft(4, 3, 0.35_dp, 0.7_dp, prepared, stat)
        ! rhs Python = 2*arange(12) - 11 em ordem C.
        do j = 1, 3
            do i = 1, 4
                rhs(i, j) = real(2 * (3 * (i - 1) + (j - 1)) - 11, dp)
            end do
        end do
        call solve_poisson_fft(rhs, prepared, result, stat)
        call laplacian(result, grid, lap, stat)
        call check(stat == POISSON_OK .and. maxval(abs(lap - rhs)) <= TOL, &
                   'L_h phi = rhs no sistema 4x3')
        call check(abs(sum(result)) <= TOL, 'solucao de media nula')
    end subroutine test_comparacao_com_sistema_denso_de_media_nula

    subroutine test_remove_media_residual()
        type(grid_type) :: grid
        type(poisson_fft_type) :: prepared
        real(dp) :: exact(8, 6), rhs(8, 6), result(8, 6), lap(8, 6), bias
        integer :: stat, i, j

        call create_grid(2.0_dp, 1.5_dp, 8, 6, grid, stat)
        call prepare_poisson_fft(8, 6, grid%dx, grid%dy, prepared, stat)
        do j = 1, 6
            do i = 1, 8
                exact(i, j) = (-1.0_dp)**(i - 1) + 0.5_dp * (-1.0_dp)**(j - 1)
            end do
        end do
        call laplacian(exact, grid, rhs, stat)
        bias = 32 * epsilon(1.0_dp) * maxval(abs(rhs))
        rhs = rhs + bias
        call solve_poisson_fft(rhs, prepared, result, stat)
        call laplacian(result, grid, lap, stat)
        call check(stat == POISSON_OK .and. maxval(abs(result - exact)) <= TOL, &
                   'media residual removida sem perder modos')
        call check(maxval(abs(lap - (rhs - numpy_mean(rhs)))) <= 0.25_dp * bias, &
                   'resolve o RHS de media nula')
    end subroutine test_remove_media_residual

    subroutine test_rejeita_media_incompativel()
        type(poisson_fft_type) :: prepared
        real(dp) :: rhs(4, 5), result(4, 5), values(3)
        integer :: stat, k
        logical :: ok

        call prepare_poisson_fft(4, 5, 0.3_dp, 0.5_dp, prepared, stat)
        values = [1.0_dp, -1.0e-100_dp, tiny(1.0_dp) * epsilon(1.0_dp)]
        ok = .true.
        do k = 1, 3
            rhs = values(k)
            call solve_poisson_fft(rhs, prepared, result, stat)
            ok = ok .and. stat == POISSON_ERR_INCOMPATIBLE
        end do
        call check(ok, 'media incompativel rejeitada (1, -1e-100, subnormal)')
    end subroutine test_rejeita_media_incompativel

    subroutine test_autovalores_subnormais_com_solucao_representavel()
        type(poisson_fft_type) :: prepared
        real(dp) :: exact(4, 4), result(4, 4)
        integer :: stat, j

        call prepare_poisson_fft(4, 4, 1.0e155_dp, 1.0e155_dp, prepared, stat)
        do j = 1, 4
            exact(:, j) = [0.0_dp, 1.0_dp, 0.0_dp, -1.0_dp]
        end do
        call solve_poisson_fft(-2.0e-310_dp * exact, prepared, result, stat)
        call check(stat == POISSON_OK .and. maxval(abs(result - exact)) <= TOL, &
                   'autovalores subnormais com solucao representavel')
    end subroutine test_autovalores_subnormais_com_solucao_representavel

    subroutine test_rhs_invalido()
        type(poisson_fft_type) :: prepared, empty
        real(dp) :: rhs(4, 5), wrong(5, 4), result(4, 5), out54(5, 4)
        integer :: stat

        call prepare_poisson_fft(4, 5, 0.3_dp, 0.5_dp, prepared, stat)
        rhs = 0.0_dp
        wrong = 0.0_dp
        call solve_poisson_fft(rhs, empty, result, stat)
        call check(stat == POISSON_ERR_DIMENSION, 'preparacao vazia')
        call solve_poisson_fft(wrong, prepared, out54, stat)
        call check(stat == POISSON_ERR_DIMENSION, 'RHS transposto')
        rhs(1, 1) = ieee_value(rhs(1, 1), ieee_quiet_nan)
        call solve_poisson_fft(rhs, prepared, result, stat)
        call check(stat == POISSON_ERR_NONFINITE, 'RHS com NaN')
    end subroutine test_rhs_invalido

end program test_poisson_fft
