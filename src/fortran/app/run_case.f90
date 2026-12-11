! Execução dos casos físicos 1-4 com escalar passivo (microetapa 10.14).
!
! Uso: run_case <caso.nml> <entrada.bin> <saida.bin>
!
! Tradução do laço de simulate_case (experiments/solver/comum/
! passive_scalar_common.py). As condições iniciais são construídas em Fortran
! (initial_conditions_mod); dt, número de passos e passos dos instantes
! armazenados vêm do namelist &caso, preenchido com o configuracao*.json da
! etapa 9 (seção 4.2 da 10.1). A cada passo:
!   avanço hidrodinâmico (advance_step), avanço do escalar com as velocidades
!   projetadas (advance_scalar), measure, scalar_diagnostics e deriva de massa.
! Os limites de simulate_case são mantidos: divergência < 1e-10 e
! |deriva de massa| < 1e-10 (e, nos casos 1-2, divergência inicial < 1e-12).
! A entrada binária não é usada. Saída: registros(21, 0:n_steps), na ordem
! M_* (13), CHI_* (7) e deriva de massa; depois, para cada instante
! armazenado, u, v, p, omega e chi. A saída padrão traz "stat N":
!   0 sucesso; 1 namelist inválido; 2 condição inicial; 3 divergência inicial;
!   4 solver; 5 escalar; 6 diagnósticos; 7 divergência; 8 deriva de massa.
! Com sucesso, traz também "tempo_solver_s T" (etapa 13): tempo de parede, por
! system_clock, da preparação do solver e do laço temporal, sem a condição
! inicial e sem a escrita da saída. O cronômetro não altera o cálculo.
program run_case
    use, intrinsic :: iso_fortran_env, only: int64
    use precision_mod, only: dp
    use grid_mod
    use operators_mod, only: divergence, vorticity
    use poisson_fft_mod, only: poisson_fft_type, prepare_poisson_fft, POISSON_OK
    use navier_stokes_mod
    use passive_scalar_mod
    use case_diagnostics_mod
    use initial_conditions_mod
    use adi_mod, only: adi_type
    implicit none

    integer, parameter :: MAX_SNAPSHOTS = 16
    integer, parameter :: N_RECORDS = MEASURE_N + SCALAR_N_DIAGNOSTICS + 1

    integer :: caso, nx, ny, n_steps, n_snapshots
    real(dp) :: lx, ly, re, pe, dt, psi0, u0, pj, rj, ax, lambda_x
    integer :: snapshot_steps(MAX_SNAPSHOTS)
    namelist /caso_fisico/ caso, lx, ly, nx, ny, re, pe, dt, n_steps, psi0, u0, pj, rj, ax, &
                           lambda_x, n_snapshots, snapshot_steps

    character(len=512) :: path_nml, path_out
    integer :: unit_nml, unit_out, ios, stat
    integer(int64) :: relogio_inicio, relogio_fim, relogio_taxa
    real(dp) :: tempo_solver

    if (command_argument_count() /= 3) then
        write(*, '(a)') 'uso: run_case <caso.nml> <entrada.bin> <saida.bin>'
        error stop 2
    end if
    call get_command_argument(1, path_nml)
    call get_command_argument(3, path_out)

    caso = 0
    nx = 0
    ny = 0
    n_steps = -1
    n_snapshots = 0
    snapshot_steps = -1
    lx = 1.0_dp
    ly = 1.0_dp
    re = 1.0_dp
    pe = 1.0_dp
    dt = 0.0_dp
    psi0 = 0.0_dp
    u0 = 0.0_dp
    pj = 0.0_dp
    rj = 0.0_dp
    ax = 0.0_dp
    lambda_x = 1.0_dp
    open(newunit=unit_nml, file=trim(path_nml), status='old', action='read', iostat=ios)
    if (ios /= 0) error stop 2
    read(unit_nml, nml=caso_fisico, iostat=ios)
    if (ios /= 0) error stop 2
    close(unit_nml)

    open(newunit=unit_out, file=trim(path_out), status='replace', action='write', &
         access='stream', form='unformatted', iostat=ios)
    if (ios /= 0) error stop 2
    tempo_solver = -1.0_dp
    call simulate(stat)
    close(unit_out)
    write(*, '(a, 1x, i0)') 'stat', stat
    if (stat == 0) write(*, '(a, 1x, es24.16)') 'tempo_solver_s', tempo_solver

contains

    subroutine simulate(stat)
        integer, intent(out) :: stat
        type(grid_type) :: grid
        type(poisson_fft_type) :: poisson
        type(ns_prepared) :: hydro_prepared
        type(ns_state) :: hydro, hydro_novo
        type(scalar_state) :: scalar, scalar_novo
        type(adi_type) :: scalar_prepared
        real(dp), allocatable :: u_star(:, :), v_star(:, :), u(:, :), v(:, :), p(:, :), chi(:, :)
        real(dp), allocatable :: div(:, :), omega(:, :), records(:, :), dados(:, :)
        real(dp), allocatable :: snapshots(:, :, :, :)
        real(dp) :: lower, upper
        integer :: step, k, stat_inner

        stat = 1
        if (n_steps < 0 .or. n_snapshots < 1 .or. n_snapshots > MAX_SNAPSHOTS) return
        if (any(snapshot_steps(:n_snapshots) < 0) .or. any(snapshot_steps(:n_snapshots) > n_steps)) return
        call create_grid(lx, ly, nx, ny, grid, stat_inner)
        if (stat_inner /= GRID_OK) return

        ! Estado inicial: prepare_case de passive_scalar_common.
        stat = 2
        allocate(u_star(nx, ny), v_star(nx, ny), u(nx, ny), v(nx, ny), p(nx, ny), chi(nx, ny), &
                 div(nx, ny), omega(nx, ny))
        call prepare_poisson_fft(nx, ny, grid%dx, grid%dy, poisson, stat_inner)
        if (stat_inner /= POISSON_OK) return
        select case (caso)
        case (1, 2)
            call kelvin_helmholtz(grid, u0, pj, rj, ax, lambda_x, u_star, v_star, stat_inner)
            if (stat_inner /= IC_OK) return
            call project_initial_velocity(u_star, v_star, grid, poisson, u, v, stat_inner)
            if (stat_inner /= IC_OK) return
            call divergence(u, v, grid, div, stat_inner)
            if (stat_inner /= 0) return
            if (.not. (maxval(abs(div)) < 1.0e-12_dp)) then
                stat = 3
                return
            end if
            call kelvin_helmholtz_scalar(grid, u0, pj, rj, ax, lambda_x, chi, stat_inner)
            if (stat_inner /= IC_OK) return
        case (3, 4)
            call vortex_dipole(grid, caso, psi0, u_star, v_star, stat_inner)
            if (stat_inner /= IC_OK) return
            call project_initial_velocity(u_star, v_star, grid, poisson, u, v, stat_inner)
            if (stat_inner /= IC_OK) return
            call vortex_dipole_scalar(grid, chi, stat_inner)
            if (stat_inner /= IC_OK) return
        case default
            stat = 1
            return
        end select
        p = 0.0_dp

        ! Laço de simulate_case.
        stat = 4
        call system_clock(relogio_inicio, relogio_taxa)
        call solve_navier_stokes(u, v, p, grid, dt, re, 0, hydro, dados, stat_inner)
        if (stat_inner /= NS_OK) return
        call prepare_navier_stokes(grid, dt, re, hydro_prepared, stat_inner)
        if (stat_inner /= NS_OK) return
        stat = 5
        call prepare_passive_scalar(grid, dt, pe, scalar_prepared, stat_inner)
        if (stat_inner /= SCALAR_OK) return
        call initial_scalar_state(chi, u, v, grid, scalar, stat_inner)
        if (stat_inner /= SCALAR_OK) return
        lower = minval(chi)
        upper = maxval(chi)
        allocate(records(N_RECORDS, 0:n_steps), snapshots(nx, ny, 5, n_snapshots))
        do step = 0, n_steps
            if (step > 0) then
                call advance_step(hydro, grid, dt, re, hydro_prepared, hydro_novo, stat_inner)
                if (stat_inner /= NS_OK) then
                    stat = 4
                    return
                end if
                hydro = hydro_novo
                call advance_scalar(scalar, hydro%u, hydro%v, grid, dt, pe, scalar_prepared, scalar_novo, stat_inner)
                if (stat_inner /= SCALAR_OK) then
                    stat = 5
                    return
                end if
                scalar = scalar_novo
            end if
            call measure(hydro, grid, dt, records(1:MEASURE_N, step), stat_inner)
            if (stat_inner == MEASURE_OK) call scalar_diagnostics(scalar%chi, grid, &
                records(MEASURE_N + 1:MEASURE_N + SCALAR_N_DIAGNOSTICS, step), stat_inner, [lower, upper])
            if (stat_inner /= 0) then
                stat = 6
                return
            end if
            records(N_RECORDS, step) = records(MEASURE_N + CHI_MASS, step) - records(MEASURE_N + CHI_MASS, 0)
            if (.not. (records(M_DIV_MAX, step) < 1.0e-10_dp)) then
                stat = 7
                return
            end if
            if (.not. (abs(records(N_RECORDS, step)) < 1.0e-10_dp)) then
                stat = 8
                return
            end if
            do k = 1, n_snapshots
                if (snapshot_steps(k) /= step) cycle
                call vorticity(hydro%u, hydro%v, grid, omega, stat_inner)
                if (stat_inner /= 0) then
                    stat = 6
                    return
                end if
                snapshots(:, :, 1, k) = hydro%u
                snapshots(:, :, 2, k) = hydro%v
                snapshots(:, :, 3, k) = hydro%p
                snapshots(:, :, 4, k) = omega
                snapshots(:, :, 5, k) = scalar%chi
            end do
        end do
        call system_clock(relogio_fim)
        tempo_solver = real(relogio_fim - relogio_inicio, dp) / real(relogio_taxa, dp)
        write(unit_out) records, snapshots
        stat = 0
    end subroutine simulate

end program run_case
