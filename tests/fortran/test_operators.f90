! Testes nativos dos operadores de diferenças finitas (microetapa 10.5).
!
! Reproduz os casos de tests/test_operators.py com índices de base 1: o
! ponto Python [i, j] é o ponto Fortran (i+1, j+1). Os casos com valores
! exatos usam igualdade de bits; a convergência exige ordem >= 1,8, como no
! Python; a identidade D_h G_h = L_h usa a tolerância 1e-10 do Python.
program test_operators
    use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan
    use precision_mod, only: dp, int64
    use grid_mod
    use operators_mod
    implicit none

    real(dp), parameter :: PI = acos(-1.0_dp)
    integer :: failures

    failures = 0
    call test_laplaciano_com_quadrado_do_espacamento_fora_da_faixa()
    call test_campos_constantes()
    call test_periodicidade_e_direcao_dos_eixos()
    call test_bordas_periodicas_e_posicoes()
    call test_identidade_discreta_em_malha_retangular()
    call test_convergencia_em_posicoes_escalonadas()
    call test_entradas_invalidas()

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
        real(dp), intent(in) :: a(:, :), b(:, :)

        same_bits = all(shape(a) == shape(b))
        if (same_bits) same_bits = all(transfer(a, [0_int64]) == transfer(b, [0_int64]))
    end function same_bits

    subroutine test_laplaciano_com_quadrado_do_espacamento_fora_da_faixa()
        type(grid_type) :: grid
        real(dp) :: field(4, 4), result(4, 4)
        integer :: stat, j

        call create_grid(4.0e155_dp, 4.0e155_dp, 4, 4, grid, stat)
        do j = 1, 4
            field(:, j) = [0.0_dp, 1.0_dp, 0.0_dp, -1.0_dp]
        end do
        call laplacian(field, grid, result, stat)
        call check(stat == OPERATORS_OK, 'laplaciano com dx**2 fora da faixa: stat')
        call check(maxval(abs(result / 1.0e-310_dp + 2 * field)) <= 1.0e-12_dp, &
                   'laplaciano com dx**2 fora da faixa: valor')
    end subroutine test_laplaciano_com_quadrado_do_espacamento_fora_da_faixa

    subroutine test_campos_constantes()
        type(grid_type) :: grid
        real(dp) :: field(4, 3), r1(4, 3), r2(4, 3), zero(4, 3)
        integer :: stat

        call create_grid(2.0_dp, 3.0_dp, 4, 3, grid, stat)
        field = 3.5_dp
        zero = 0.0_dp
        call derivative_x(field, grid, r1, stat)
        call check(stat == OPERATORS_OK .and. same_bits(r1, zero), 'derivada x de constante')
        call derivative_y(field, grid, r1, stat)
        call check(same_bits(r1, zero), 'derivada y de constante')
        call laplacian(field, grid, r1, stat)
        call check(same_bits(r1, zero), 'laplaciano de constante')
        call pressure_gradient(field, grid, r1, r2, stat)
        call check(same_bits(r1, zero) .and. same_bits(r2, zero), 'gradiente de constante')
        call divergence(field, -field, grid, r1, stat)
        call check(same_bits(r1, zero), 'divergencia de constantes')
        call vorticity(field, -field, grid, r1, stat)
        call check(same_bits(r1, zero), 'vorticidade de constantes')
    end subroutine test_campos_constantes

    subroutine test_periodicidade_e_direcao_dos_eixos()
        type(grid_type) :: grid
        real(dp) :: field(4, 3), result(4, 3), expected(4, 3)
        integer :: stat

        call create_grid(2.0_dp, 3.0_dp, 4, 3, grid, stat)
        field = 0.0_dp
        field(1, 1) = 1.0_dp

        expected = 0.0_dp
        expected(4, 1) = 1.0_dp
        expected(2, 1) = -1.0_dp
        call derivative_x(field, grid, result, stat)
        call check(same_bits(result, expected), 'derivada x: periodicidade e eixo')

        expected = 0.0_dp
        expected(1, 3) = 0.5_dp
        expected(1, 2) = -0.5_dp
        call derivative_y(field, grid, result, stat)
        call check(same_bits(result, expected), 'derivada y: periodicidade e eixo')

        expected = 0.0_dp
        expected(1, 1) = -10.0_dp
        expected(2, 1) = 4.0_dp
        expected(4, 1) = 4.0_dp
        expected(1, 2) = 1.0_dp
        expected(1, 3) = 1.0_dp
        call laplacian(field, grid, result, stat)
        call check(same_bits(result, expected), 'laplaciano: periodicidade e eixo')
    end subroutine test_periodicidade_e_direcao_dos_eixos

    subroutine test_bordas_periodicas_e_posicoes()
        type(grid_type) :: grid
        real(dp), dimension(4, 3) :: p, u, v, gx, gy, result, expected
        integer :: stat

        call create_grid(2.0_dp, 3.0_dp, 4, 3, grid, stat)
        p = 0.0_dp
        p(4, 3) = 1.0_dp
        u = 0.0_dp
        v = 0.0_dp
        u(1, 1) = 1.0_dp
        v(1, 1) = 2.0_dp

        call pressure_gradient(p, grid, gx, gy, stat)
        expected = 0.0_dp
        expected(1, 3) = -2.0_dp
        expected(4, 3) = 2.0_dp
        call check(same_bits(gx, expected), 'gradiente x nas faces de u')
        expected = 0.0_dp
        expected(4, 1) = -1.0_dp
        expected(4, 3) = 1.0_dp
        call check(same_bits(gy, expected), 'gradiente y nas faces de v')

        call divergence(u, v, grid, result, stat)
        expected = 0.0_dp
        expected(1, 1) = -4.0_dp
        expected(4, 1) = 2.0_dp
        expected(1, 3) = 2.0_dp
        call check(same_bits(result, expected), 'divergencia nos centros')

        call vorticity(u, v, grid, result, stat)
        expected = 0.0_dp
        expected(1, 1) = 3.0_dp
        expected(2, 1) = -4.0_dp
        expected(1, 2) = 1.0_dp
        call check(same_bits(result, expected), 'vorticidade nos vertices')
    end subroutine test_bordas_periodicas_e_posicoes

    subroutine test_identidade_discreta_em_malha_retangular()
        type(grid_type) :: grid
        real(dp), dimension(4, 3) :: p, gx, gy, div, lap
        integer :: stat, i, j

        call create_grid(2.0_dp, 3.0_dp, 4, 3, grid, stat)
        ! np.arange(12).reshape(4, 3): p[i, j] = 3 i + j em base 0.
        do j = 1, 3
            do i = 1, 4
                p(i, j) = real(3 * (i - 1) + (j - 1), dp)
            end do
        end do
        call pressure_gradient(p, grid, gx, gy, stat)
        call divergence(gx, gy, grid, div, stat)
        call laplacian(p, grid, lap, stat)
        call check(maxval(abs(div - lap)) <= 1.0e-12_dp, 'D_h G_h = L_h em malha 4x3')
    end subroutine test_identidade_discreta_em_malha_retangular

    !> Ordem observada >= 1,8 entre n = 32 e 64 e erros decrescentes.
    subroutine test_convergencia_em_posicoes_escalonadas()
        integer, parameter :: NS(3) = [16, 32, 64]
        real(dp) :: errors(6, 3), identity
        integer :: k, m
        logical :: decreasing, order

        identity = 0.0_dp
        do k = 1, 3
            call errors_for(NS(k), errors(:, k), identity)
        end do
        decreasing = .true.
        order = .true.
        do m = 1, 6
            decreasing = decreasing .and. errors(m, 1) > errors(m, 2) .and. &
                         errors(m, 2) > errors(m, 3) .and. errors(m, 3) > 0.0_dp
            order = order .and. log(errors(m, 2) / errors(m, 3)) / log(2.0_dp) >= 1.8_dp
        end do
        call check(decreasing, 'erros decrescem com o refinamento (6 operadores)')
        call check(order, 'ordem observada >= 1,8 (6 operadores)')
        call check(identity <= 1.0e-10_dp, 'D_h G_h = L_h em malhas 16, 32, 64')
    end subroutine test_convergencia_em_posicoes_escalonadas

    !> Erros máximos de dx, L, Gx, D e omega contra as derivadas exatas de sin.
    subroutine errors_for(n, errors, identity)
        integer, intent(in) :: n
        real(dp), intent(out) :: errors(6)
        real(dp), intent(inout) :: identity
        type(grid_type) :: grid
        real(dp), dimension(n, n) :: p, u, v, r1, r2, exact, gx, gy
        real(dp) :: k2
        integer :: stat, i, j

        call create_grid(1.0_dp, 1.0_dp, n, n, grid, stat)
        k2 = 2 * PI
        do j = 1, n
            do i = 1, n
                p(i, j) = sin(k2 * grid%x_secondary(i)) * sin(k2 * grid%y_secondary(j))
                u(i, j) = sin(k2 * grid%x_primary(i)) * sin(k2 * grid%y_secondary(j))
                v(i, j) = sin(k2 * grid%x_secondary(i)) * sin(k2 * grid%y_primary(j))
            end do
        end do

        call derivative_x(p, grid, r1, stat)
        do j = 1, n
            do i = 1, n
                exact(i, j) = k2 * cos(k2 * grid%x_secondary(i)) * sin(k2 * grid%y_secondary(j))
            end do
        end do
        errors(1) = maxval(abs(r1 - exact))
        call derivative_y(p, grid, r1, stat)
        do j = 1, n
            do i = 1, n
                exact(i, j) = k2 * sin(k2 * grid%x_secondary(i)) * cos(k2 * grid%y_secondary(j))
            end do
        end do
        errors(2) = maxval(abs(r1 - exact))
        call laplacian(p, grid, r1, stat)
        errors(3) = maxval(abs(r1 + 2 * k2**2 * p))
        call pressure_gradient(p, grid, gx, gy, stat)
        do j = 1, n
            do i = 1, n
                exact(i, j) = k2 * cos(k2 * grid%x_primary(i)) * sin(k2 * grid%y_secondary(j))
            end do
        end do
        errors(4) = maxval(abs(gx - exact))
        call divergence(u, v, grid, r1, stat)
        do j = 1, n
            do i = 1, n
                exact(i, j) = k2 * cos(k2 * grid%x_secondary(i)) * sin(k2 * grid%y_secondary(j)) &
                              + k2 * sin(k2 * grid%x_secondary(i)) * cos(k2 * grid%y_secondary(j))
            end do
        end do
        errors(5) = maxval(abs(r1 - exact))
        call vorticity(u, v, grid, r1, stat)
        do j = 1, n
            do i = 1, n
                exact(i, j) = k2 * cos(k2 * grid%x_primary(i)) * sin(k2 * grid%y_primary(j)) &
                              - k2 * sin(k2 * grid%x_primary(i)) * cos(k2 * grid%y_primary(j))
            end do
        end do
        errors(6) = maxval(abs(r1 - exact))

        call divergence(gx, gy, grid, r1, stat)
        call laplacian(p, grid, r2, stat)
        identity = max(identity, maxval(abs(r1 - r2)))
    end subroutine errors_for

    subroutine test_entradas_invalidas()
        type(grid_type) :: grid, empty
        real(dp) :: field(4, 3), wrong(3, 4), result(4, 3), small(4, 2), small2(4, 3), nan
        integer :: stat

        call create_grid(2.0_dp, 3.0_dp, 4, 3, grid, stat)
        field = 1.0_dp
        wrong = 1.0_dp
        call laplacian(wrong, grid, result, stat)
        call check(stat == OPERATORS_ERR_DIMENSION, 'campo transposto rejeitado')
        call derivative_x(field, grid, small, stat)
        call check(stat == OPERATORS_ERR_DIMENSION, 'saida de forma errada rejeitada')
        call divergence(field, wrong, grid, result, stat)
        call check(stat == OPERATORS_ERR_DIMENSION, 'v de forma errada rejeitado')
        call vorticity(field, field, empty, result, stat)
        call check(stat == OPERATORS_ERR_DIMENSION, 'malha nao criada rejeitada')
        nan = ieee_value(nan, ieee_quiet_nan)
        field(2, 2) = nan
        call derivative_y(field, grid, result, stat)
        call check(stat == OPERATORS_ERR_NONFINITE, 'NaN rejeitado')
        call pressure_gradient(field, grid, result, small2, stat)
        call check(stat == OPERATORS_ERR_NONFINITE, 'NaN rejeitado no gradiente')
    end subroutine test_entradas_invalidas

end program test_operators
