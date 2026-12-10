! Testes nativos do ADI e do calor implícito (microetapa 10.7).
!
! Reproduz tests/test_adi.py e tests/test_heat_implicit.py: sistemas
! direcionais da malha 4x3 (caso_fatorado), coeficientes extremos, a solução
! fatorada conhecida, o passo de Crank-Nicolson/ADI contra a amplitude
! discreta (Exercício 12.3, malha 20x50, dt = 2/41) e o laço até a tolerância.
! Tolerâncias do Python: 1e-12.
program test_adi
    use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan, ieee_positive_inf
    use precision_mod, only: dp
    use grid_mod
    use linear_solvers_mod, only: solve_cyclic_thomas, THOMAS_OK
    use adi_mod
    use heat_implicit_mod
    implicit none

    real(dp), parameter :: PI = acos(-1.0_dp)
    real(dp), parameter :: TOL = 1.0e-12_dp
    integer :: failures
    type(grid_type) :: grid
    real(dp), allocatable :: mode(:, :), source(:, :), initial(:, :)
    real(dp) :: dt

    failures = 0
    call test_sistemas_periodicos_em_malha_retangular()
    call test_parametros_invalidos()
    call test_coeficientes_representaveis_com_produto_extremo()
    call test_resolucao_fatorada()
    call test_lado_direito_invalido()
    call setup_heat()
    call test_passos_contra_amplitude_discreta()
    call test_passo_invalido_e_preparacao_incompativel()
    call test_laco_para_por_tolerancia()
    call test_laco_limite_e_limiar_estrito()
    call test_laco_com_residuo_requerido()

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

    !> Matrizes de caso_fatorado: malha 2x3 com 4x3 pontos e dt = 0,5.
    subroutine matrices(mx, my)
        real(dp), intent(out) :: mx(4, 4), my(3, 3)

        mx = reshape([3.0_dp, -1.0_dp, 0.0_dp, -1.0_dp, -1.0_dp, 3.0_dp, -1.0_dp, 0.0_dp, &
                      0.0_dp, -1.0_dp, 3.0_dp, -1.0_dp, -1.0_dp, 0.0_dp, -1.0_dp, 3.0_dp], [4, 4])
        my = reshape([1.5_dp, -0.25_dp, -0.25_dp, -0.25_dp, 1.5_dp, -0.25_dp, &
                      -0.25_dp, -0.25_dp, 1.5_dp], [3, 3])
    end subroutine matrices

    subroutine test_sistemas_periodicos_em_malha_retangular()
        type(grid_type) :: g
        type(adi_type) :: prepared
        real(dp) :: mx(4, 4), my(3, 3), x4(4), x3(3), e4(4, 4), e3(3, 3)
        integer :: stat, k
        logical :: ok

        call create_grid(2.0_dp, 3.0_dp, 4, 3, g, stat)
        call prepare_adi(g, 0.5_dp, 1.0_dp, prepared, stat)
        call check(stat == ADI_OK, 'preparacao 4x3')
        call matrices(mx, my)
        e4 = 0.0_dp
        e3 = 0.0_dp
        do k = 1, 4
            e4(k, k) = 1.0_dp
        end do
        do k = 1, 3
            e3(k, k) = 1.0_dp
        end do
        ok = .true.
        do k = 1, 4
            call solve_cyclic_thomas(prepared%system_x, mx(:, k), x4, stat)
            ok = ok .and. stat == THOMAS_OK .and. maxval(abs(x4 - e4(:, k))) <= TOL
        end do
        call check(ok, 'sistema x: colunas da identidade')
        ok = .true.
        do k = 1, 3
            call solve_cyclic_thomas(prepared%system_y, my(:, k), x3, stat)
            ok = ok .and. stat == THOMAS_OK .and. maxval(abs(x3 - e3(:, k))) <= TOL
        end do
        call check(ok, 'sistema y: colunas da identidade')
    end subroutine test_sistemas_periodicos_em_malha_retangular

    subroutine test_parametros_invalidos()
        type(grid_type) :: g
        type(adi_type) :: prepared
        real(dp) :: nan, inf, values(4)
        integer :: stat, k
        logical :: ok

        nan = ieee_value(nan, ieee_quiet_nan)
        inf = ieee_value(inf, ieee_positive_inf)
        call create_grid(2.0_dp, 3.0_dp, 4, 3, g, stat)
        values = [0.0_dp, -0.5_dp, inf, nan]
        ok = .true.
        do k = 1, 4
            call prepare_adi(g, values(k), 1.0_dp, prepared, stat)
            ok = ok .and. stat == ADI_ERR_TIME_STEP .and. prepared%nx == 0
        end do
        call check(ok, 'dt invalido (0, -0,5, inf, NaN)')
        call prepare_adi(g, huge(1.0_dp), 1.0_dp, prepared, stat)
        call check(stat == ADI_ERR_COEFFICIENTS, 'dt = max float: coeficientes')
        call prepare_adi(g, 3.5e307_dp, 1.0_dp, prepared, stat)
        call check(stat == ADI_ERR_COEFFICIENTS, 'dt = 3,5e307: 1 + 3 beta estoura')
        values(1:3) = [-0.5_dp, inf, nan]
        ok = .true.
        do k = 1, 3
            call prepare_adi(g, 0.5_dp, values(k), prepared, stat)
            ok = ok .and. stat == ADI_ERR_DIFFUSIVITY
        end do
        call check(ok, 'kappa invalido (-0,5, inf, NaN)')
        g%dx = 0.0_dp
        call prepare_adi(g, 0.5_dp, 1.0_dp, prepared, stat)
        call check(stat == ADI_ERR_SPACING, 'dx nulo')
    end subroutine test_parametros_invalidos

    subroutine test_coeficientes_representaveis_com_produto_extremo()
        type(grid_type) :: g, unit
        type(adi_type) :: prepared, unit_prepared
        real(dp) :: rhs(4, 3), r1(4, 3), r2(4, 3)
        integer :: stat, i, j

        call create_grid(4.0e200_dp, 3.0e200_dp, 4, 3, g, stat)
        call prepare_adi(g, 1.0e200_dp, 1.0e200_dp, prepared, stat)
        call check(stat == ADI_OK, 'kappa dt = 1e400 com beta representavel')
        call create_grid(4.0_dp, 3.0_dp, 4, 3, unit, stat)
        call prepare_adi(unit, 1.0_dp, 1.0_dp, unit_prepared, stat)
        do j = 1, 3
            do i = 1, 4
                rhs(i, j) = real(3 * (i - 1) + (j - 1), dp)
            end do
        end do
        call solve_adi(rhs, prepared, r1, stat)
        call solve_adi(rhs, unit_prepared, r2, stat)
        call check(maxval(abs(r1 - r2)) <= TOL, 'produto extremo = malha unitaria')
    end subroutine test_coeficientes_representaveis_com_produto_extremo

    !> (A_y kron A_x) vec_F(expected) = vec_F(rhs): ADI deve recuperar expected.
    subroutine test_resolucao_fatorada()
        type(grid_type) :: g
        type(adi_type) :: prepared
        real(dp) :: mx(4, 4), my(3, 3), expected(4, 3), rhs(4, 3), result(4, 3)
        integer :: stat

        call create_grid(2.0_dp, 3.0_dp, 4, 3, g, stat)
        call prepare_adi(g, 0.5_dp, 1.0_dp, prepared, stat)
        call matrices(mx, my)
        expected = reshape([1.0_dp, -2.0_dp, 0.0_dp, 3.0_dp, -1.0_dp, 0.0_dp, 1.0_dp, -0.5_dp, &
                            0.5_dp, -0.5_dp, 2.0_dp, -1.0_dp], [4, 3])
        ! kron(My, Mx) aplicado ao vetor em ordem Fortran = Mx E My^T.
        rhs = matmul(matmul(mx, expected), transpose(my))
        call solve_adi(rhs, prepared, result, stat)
        call check(stat == ADI_OK .and. maxval(abs(result - expected)) <= TOL, &
                   'solucao fatorada conhecida')
    end subroutine test_resolucao_fatorada

    subroutine test_lado_direito_invalido()
        type(grid_type) :: g
        type(adi_type) :: prepared, empty
        real(dp) :: wrong(3, 4), narrow(4, 2), rhs(4, 3), out43(4, 3), out34(3, 4), out42(4, 2)
        integer :: stat

        call create_grid(2.0_dp, 3.0_dp, 4, 3, g, stat)
        call prepare_adi(g, 0.5_dp, 1.0_dp, prepared, stat)
        wrong = 0.0_dp
        narrow = 0.0_dp
        call solve_adi(wrong, prepared, out34, stat)
        call check(stat == ADI_ERR_DIMENSION, 'RHS transposto rejeitado')
        call solve_adi(narrow, prepared, out42, stat)
        call check(stat == ADI_ERR_DIMENSION, 'RHS 4x2 rejeitado')
        rhs = 0.0_dp
        call solve_adi(rhs, empty, out43, stat)
        call check(stat == ADI_ERR_DIMENSION, 'preparacao vazia rejeitada')
        rhs(1, 1) = ieee_value(rhs(1, 1), ieee_positive_inf)
        call solve_adi(rhs, prepared, out43, stat)
        call check(stat == ADI_ERR_NONFINITE, 'RHS infinito rejeitado')
    end subroutine test_lado_direito_invalido

    !> create_heat_case(20, 50), dt = 2/41.
    subroutine setup_heat()
        integer :: stat, i, j

        call create_grid(1.0_dp, 2.0_dp, 20, 50, grid, stat)
        allocate(mode(20, 50), source(20, 50), initial(20, 50))
        do j = 1, 50
            do i = 1, 20
                mode(i, j) = sin(2 * PI * grid%x_primary(i)) * cos(PI * grid%y_secondary(j))
            end do
        end do
        source = 5 * PI**2 * mode
        initial = 0.0_dp
        dt = 2.0_dp / 41
    end subroutine setup_heat

    !> amplitude_discreta de experiments/calor/caso_periodico.py.
    real(dp) function discrete_amplitude(amplitude, kappa)
        real(dp), intent(in) :: amplitude, kappa
        real(dp) :: lambda_x, lambda_y, factor, residual

        lambda_x = 4 * sin(PI / grid%nx)**2 / grid%dx**2
        lambda_y = 4 * sin(PI / grid%ny)**2 / grid%dy**2
        factor = (1 + kappa * dt * lambda_x / 2) * (1 + kappa * dt * lambda_y / 2)
        residual = 5 * PI**2 - kappa * (lambda_x + lambda_y) * amplitude
        discrete_amplitude = amplitude + dt * residual / factor
    end function discrete_amplitude

    subroutine test_passos_contra_amplitude_discreta()
        type(adi_type) :: prepared
        real(dp) :: result(20, 50), kappas(3)
        integer :: stat, k
        logical :: ok

        call prepare_adi(grid, dt, 1.0_dp, prepared, stat)
        call heat_step(initial, source, grid, dt, prepared, 1.0_dp, result, stat)
        call check(stat == IMPLICIT_OK .and. maxval(abs(result - discrete_amplitude(0.0_dp, 1.0_dp) &
                   * mode)) <= TOL, 'primeiro passo a partir de zero')
        kappas = [1.0_dp, 0.25_dp, 0.0_dp]
        ok = .true.
        do k = 1, 3
            call prepare_adi(grid, dt, kappas(k), prepared, stat)
            call heat_step(0.25_dp * mode, source, grid, dt, prepared, kappas(k), result, stat)
            ok = ok .and. stat == IMPLICIT_OK .and. &
                 maxval(abs(result - discrete_amplitude(0.25_dp, kappas(k)) * mode)) <= TOL
        end do
        call check(ok, 'passo com campo nao nulo, kappa = 1, 0,25 e 0')
    end subroutine test_passos_contra_amplitude_discreta

    subroutine test_passo_invalido_e_preparacao_incompativel()
        type(adi_type) :: prepared
        type(grid_type) :: other
        real(dp) :: result(20, 50), invalid(50, 20), bad(20, 50)
        integer :: stat

        call prepare_adi(grid, dt, 1.0_dp, prepared, stat)
        invalid = 0.0_dp
        call heat_step(invalid, source, grid, dt, prepared, 1.0_dp, result, stat)
        call check(stat == IMPLICIT_ERR_DIMENSION, 'campo transposto')
        bad = initial
        bad(1, 1) = ieee_value(bad(1, 1), ieee_quiet_nan)
        call heat_step(initial, bad, grid, dt, prepared, 1.0_dp, result, stat)
        call check(stat == IMPLICIT_ERR_NONFINITE, 'fonte com NaN')
        call heat_step(initial, source, grid, -dt, prepared, 1.0_dp, result, stat)
        call check(stat == IMPLICIT_ERR_PARAMETER, 'dt negativo')
        call heat_step(initial, source, grid, dt / 2, prepared, 1.0_dp, result, stat)
        call check(stat == IMPLICIT_ERR_PREPARED, 'dt diferente da preparacao')
        call heat_step(initial, source, grid, dt, prepared, 0.25_dp, result, stat)
        call check(stat == IMPLICIT_ERR_PREPARED, 'kappa diferente da preparacao')
        call create_grid(2.0_dp, 2.0_dp, 20, 50, other, stat)
        call heat_step(initial, source, other, dt, prepared, 1.0_dp, result, stat)
        call check(stat == IMPLICIT_ERR_PREPARED, 'dx diferente da preparacao')
    end subroutine test_passo_invalido_e_preparacao_incompativel

    subroutine test_laco_para_por_tolerancia()
        type(heat_result) :: result
        real(dp) :: amplitude, final_amplitude, expected_epsilon
        integer :: stat, k

        call solve_heat(initial, source, grid, dt, 1.0e-6_dp, 1000, 1.0_dp, result, stat)
        call check(stat == IMPLICIT_OK .and. result%stop_reason == 'tolerance' .and. &
                   result%iterations == 5, 'para por tolerancia em 5 passos')
        call check(size(result%epsilon_history) == 5 .and. result%epsilon < 1.0e-6_dp &
                   .and. result%stationary_residual < 1.0e-5_dp, 'historico e residuo')
        amplitude = 0.0_dp
        do k = 1, 4
            amplitude = discrete_amplitude(amplitude, 1.0_dp)
        end do
        final_amplitude = discrete_amplitude(amplitude, 1.0_dp)
        expected_epsilon = sqrt(grid%dx * grid%dy * sum(((final_amplitude - amplitude) * mode)**2))
        call check(maxval(abs(result%u - final_amplitude * mode)) <= TOL .and. &
                   abs(result%epsilon - expected_epsilon) <= TOL, 'campo e epsilon finais')
    end subroutine test_laco_para_por_tolerancia

    subroutine test_laco_limite_e_limiar_estrito()
        type(heat_result) :: first, equal, above, small
        real(dp) :: tiny_source(20, 50), expected
        integer :: stat

        call solve_heat(initial, source, grid, dt, 1.0e-6_dp, 1, 1.0_dp, first, stat)
        call check(first%stop_reason == 'max_iter' .and. first%iterations == 1 .and. &
                   first%epsilon >= 1.0e-6_dp, 'para no limite de passos')
        call check(maxval(abs(first%u - discrete_amplitude(0.0_dp, 1.0_dp) * mode)) <= TOL, &
                   'retorna o ultimo avanco')
        call solve_heat(initial, source, grid, dt, first%epsilon, 1, 1.0_dp, equal, stat)
        call solve_heat(initial, source, grid, dt, nearest(first%epsilon, 1.0_dp), 1, 1.0_dp, &
                        above, stat)
        call check(equal%stop_reason == 'max_iter' .and. above%stop_reason == 'tolerance', &
                   'limiar estrito epsilon < tol')
        tiny_source = 1.0e-200_dp
        call solve_heat(initial, tiny_source, grid, dt, 1.0e-210_dp, 1, 1.0_dp, small, stat)
        expected = (dt * 1.0e-200_dp) * sqrt(grid%lx * grid%ly)
        call check(small%stop_reason == 'max_iter' .and. &
                   abs(small%epsilon - expected) <= 1.0e-12_dp * expected, &
                   'incremento pequeno com norma representavel')
    end subroutine test_laco_limite_e_limiar_estrito

    subroutine test_laco_com_residuo_requerido()
        type(heat_result) :: result
        real(dp) :: nan
        integer :: stat

        call solve_heat(initial, source, grid, 1.0e-9_dp, 1.0e-6_dp, 2, 1.0_dp, result, stat, &
                        residual_tol=1.0e-5_dp)
        call check(result%stop_reason == 'max_iter' .and. result%iterations == 2 .and. &
                   result%epsilon < 1.0e-6_dp .and. result%stationary_residual > 49, &
                   'residuo requerido impede parada prematura')
        call solve_heat(initial, source, grid, dt, 1.0e-6_dp, 5, 1.0_dp, result, stat, &
                        residual_tol=1.0e-5_dp)
        call check(result%stop_reason == 'tolerance' .and. result%iterations == 5, &
                   'converge com residuo requerido')
        nan = ieee_value(nan, ieee_quiet_nan)
        call solve_heat(initial, source, grid, dt, 1.0e-6_dp, 1, 1.0_dp, result, stat, &
                        residual_tol=nan)
        call check(stat == IMPLICIT_ERR_PARAMETER, 'tolerancia de residuo NaN')
        call solve_heat(initial, source, grid, dt, 1.0e-6_dp, 0, 1.0_dp, result, stat)
        call check(stat == IMPLICIT_ERR_PARAMETER, 'max_iter = 0')
    end subroutine test_laco_com_residuo_requerido

end program test_adi
