! Testes nativos do calor explícito (microetapa 10.6).
!
! Reproduz tests/test_heat_explicit.py: malha 20x50 em [0,1)x[0,2), modo
! sin(2 pi x) cos(pi y) nas posições de u e fonte 5 pi^2 vezes o modo
! (Exercício 12.2). Tolerâncias do Python: 1e-12 e 1e-15 no passo temporal.
program test_heat_explicit
    use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan, ieee_positive_inf
    use precision_mod, only: dp
    use grid_mod
    use heat_explicit_mod
    implicit none

    real(dp), parameter :: PI = acos(-1.0_dp)
    integer :: failures
    type(grid_type) :: grid
    real(dp), allocatable :: mode(:, :), source(:, :)

    failures = 0
    call setup()
    call test_passo_temporal_do_exercicio()
    call test_passo_temporal_com_um_espacamento_muito_grande()
    call test_primeiro_passo_e_entradas_preservadas()
    call test_dez_passos_contra_amplitude_discreta()
    call test_evolucao_ate_o_equilibrio()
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

    subroutine setup()
        integer :: stat, i, j

        call create_grid(1.0_dp, 2.0_dp, 20, 50, grid, stat)
        allocate(mode(20, 50), source(20, 50))
        do j = 1, 50
            do i = 1, 20
                mode(i, j) = sin(2 * PI * grid%x_primary(i)) * cos(PI * grid%y_secondary(j))
            end do
        end do
        source = 5 * PI**2 * mode
    end subroutine setup

    subroutine test_passo_temporal_do_exercicio()
        real(dp) :: dt
        integer :: stat

        call stable_time_step(grid, 1.0_dp, dt, stat)
        call check(stat == HEAT_OK .and. abs(dt - 1.0_dp / 2050) <= 1.0e-15_dp, 'dt = 1/2050')
        call check(dt * (1 / grid%dx**2 + 1 / grid%dy**2) <= 0.5_dp, 'limite de estabilidade')
    end subroutine test_passo_temporal_do_exercicio

    subroutine test_passo_temporal_com_um_espacamento_muito_grande()
        type(grid_type) :: big
        real(dp) :: dt
        integer :: stat

        call create_grid(4.0e155_dp, 2.0_dp, 4, 4, big, stat)
        call stable_time_step(big, 1.0_dp, dt, stat)
        call check(stat == HEAT_OK .and. abs(dt - 0.125_dp) <= 1.0e-15_dp, 'dx enorme: dt = 0,125')
    end subroutine test_passo_temporal_com_um_espacamento_muito_grande

    subroutine test_primeiro_passo_e_entradas_preservadas()
        real(dp) :: dt, initial(20, 50), result(20, 50)
        integer :: stat

        call stable_time_step(grid, 1.0_dp, dt, stat)
        initial = 0.0_dp
        call heat_step(initial, source, grid, dt, result, stat)
        call check(stat == HEAT_OK, 'primeiro passo: stat')
        call check(maxval(abs(result - dt * source)) <= 1.0e-12_dp, 'primeiro passo = dt * fonte')
    end subroutine test_primeiro_passo_e_entradas_preservadas

    subroutine test_dez_passos_contra_amplitude_discreta()
        real(dp) :: dt, eigenvalue, amplitude, result(20, 50), next(20, 50)
        integer :: stat, step

        call stable_time_step(grid, 1.0_dp, dt, stat)
        eigenvalue = 4 * sin(PI / 20)**2 / grid%dx**2 + 4 * sin(PI / 50)**2 / grid%dy**2
        amplitude = 5 * PI**2 / eigenvalue * (1 - (1 - dt * eigenvalue)**10)
        result = 0.0_dp
        do step = 1, 10
            call heat_step(result, source, grid, dt, next, stat)
            result = next
        end do
        call check(maxval(abs(result - amplitude * mode)) <= 1.0e-12_dp, &
                   'dez passos contra a amplitude discreta')
    end subroutine test_dez_passos_contra_amplitude_discreta

    !> run_simulation: para quando sqrt(dx dy sum((u_next-u)^2)) < 1e-6.
    subroutine test_evolucao_ate_o_equilibrio()
        real(dp) :: dt, u(20, 50), next(20, 50), epsilon
        integer :: stat, step

        call stable_time_step(grid, 1.0_dp, dt, stat)
        u = 0.0_dp
        epsilon = huge(1.0_dp)
        do step = 1, 1000
            call heat_step(u, source, grid, dt, next, stat)
            epsilon = sqrt(grid%dx * grid%dy * sum((next - u)**2))
            u = next
            if (epsilon < 1.0e-6_dp) exit
        end do
        call check(step > 100 .and. step <= 1000 .and. epsilon < 1.0e-6_dp, &
                   'equilibrio antes de 1000 passos e depois do passo 100')
        ! Erro de discretização O(h^2) contra o modo contínuo, só como ordem de grandeza.
        call check(maxval(abs(u - mode)) < 1.0e-2_dp, 'equilibrio proximo do modo continuo')
    end subroutine test_evolucao_ate_o_equilibrio

    subroutine test_entradas_invalidas()
        real(dp) :: dt, valid(20, 50), invalid(50, 20), result(20, 50), bad, cfls(5)
        integer :: stat, k
        logical :: ok

        bad = ieee_value(bad, ieee_quiet_nan)
        cfls = [0.0_dp, -0.1_dp, 1.01_dp, bad, ieee_value(bad, ieee_positive_inf)]
        ok = .true.
        do k = 1, 5
            call stable_time_step(grid, cfls(k), dt, stat)
            ok = ok .and. stat == HEAT_ERR_PARAMETER
        end do
        call check(ok, 'cfl invalido rejeitado (0, -0,1, 1,01, NaN, inf)')

        call stable_time_step(grid, 1.0_dp, dt, stat)
        valid = 0.0_dp
        invalid = 0.0_dp
        call heat_step(invalid, source, grid, dt, result, stat)
        call check(stat == HEAT_ERR_DIMENSION, 'campo transposto rejeitado')
        call heat_step(valid, invalid, grid, dt, result, stat)
        call check(stat == HEAT_ERR_DIMENSION, 'fonte transposta rejeitada')
        valid(1, 1) = bad
        call heat_step(valid, source, grid, dt, result, stat)
        call check(stat == HEAT_ERR_NONFINITE, 'campo com NaN rejeitado')
        valid(1, 1) = 0.0_dp
        call heat_step(valid, source, grid, 1.0001_dp * dt, result, stat)
        call check(stat == HEAT_ERR_PARAMETER, 'dt acima do limite estavel rejeitado')
        call heat_step(valid, source, grid, -dt, result, stat)
        call check(stat == HEAT_ERR_PARAMETER, 'dt negativo rejeitado')
    end subroutine test_entradas_invalidas

end program test_heat_explicit
