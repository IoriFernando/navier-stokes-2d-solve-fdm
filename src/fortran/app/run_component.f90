! Programa de validação cruzada dos componentes (microetapas 10.4 a 10.12).
!
! Uso: run_component <componente.nml> <entrada.bin> <saida.bin>
!
! O namelist &componente escolhe a rotina (nome) e seus parâmetros escalares.
! A entrada e a saída são streams float64 sem cabeçalho, em ordem Fortran; o
! script Python conhece a forma de cada bloco. A saída padrão traz "stat N".
! Este programa só lê, chama a rotina e grava: não há cálculo próprio aqui.
! No ramo solve_navier_stokes, a saída padrão traz também "tempo_solver_s T"
! (etapa 13): tempo de parede da chamada, por system_clock, sem leitura e
! escrita dos binários. O cronômetro não altera o cálculo.
program run_component
    use, intrinsic :: iso_fortran_env, only: int64
    use precision_mod, only: dp
    use grid_mod
    use operators_mod
    use heat_explicit_mod
    use adi_mod
    use heat_implicit_mod, only: implicit_step => heat_step, solve_heat, heat_result, IMPLICIT_OK
    use reductions_mod
    use poisson_fft_mod
    use projection_mod
    use convection_mod
    use time_integration_mod
    use predictor_mod
    use navier_stokes_mod
    use passive_scalar_mod
    use case_diagnostics_mod
    implicit none

    character(len=32) :: nome
    real(dp) :: lx, ly
    integer :: nx, ny, indice, periodo, n_steps
    real(dp) :: dt, cfl, kappa, tol, residual_tol, re
    integer :: indice_periodico, step, max_iter, historico
    real(dp) :: pe, lower, upper, tempo
    integer :: faixa, iteracao, snapshot_stride
    character(len=512) :: snapshot_dir
    namelist /componente/ nome, lx, ly, nx, ny, indice, periodo, dt, cfl, n_steps, kappa, &
                          tol, max_iter, residual_tol, re, historico, pe, faixa, lower, upper, &
                          tempo, iteracao, snapshot_dir, snapshot_stride

    character(len=512) :: path_nml, path_in, path_out
    integer :: unit_nml, unit_in, unit_out, ios, stat
    integer(int64) :: relogio_inicio, relogio_fim, relogio_taxa
    real(dp) :: tempo_solver
    type(grid_type) :: grid
    type(adi_type) :: adi
    type(heat_result) :: heat
    type(poisson_fft_type) :: poisson
    type(ns_state) :: estado
    type(scalar_state) :: escalar, escalar_novo
    real(dp), allocatable :: f(:, :, :), r(:, :, :), diagnosticos(:, :)

    if (command_argument_count() /= 3) then
        write(*, '(a)') 'uso: run_component <componente.nml> <entrada.bin> <saida.bin>'
        error stop 2
    end if
    call get_command_argument(1, path_nml)
    call get_command_argument(2, path_in)
    call get_command_argument(3, path_out)

    nome = ''
    lx = 1.0_dp
    ly = 1.0_dp
    nx = 0
    ny = 0
    indice = 0
    periodo = 0
    dt = 0.0_dp
    cfl = 0.0_dp
    n_steps = 0
    kappa = 1.0_dp
    tol = 0.0_dp
    max_iter = 0
    residual_tol = 0.0_dp
    re = 1.0_dp
    historico = 0
    pe = 1.0_dp
    faixa = 0
    lower = 0.0_dp
    upper = 0.0_dp
    tempo = 0.0_dp
    iteracao = 0
    snapshot_dir = ''
    snapshot_stride = 0
    tempo_solver = -1.0_dp
    open(newunit=unit_nml, file=trim(path_nml), status='old', action='read', iostat=ios)
    if (ios /= 0) error stop 2
    read(unit_nml, nml=componente, iostat=ios)
    if (ios /= 0) error stop 2
    close(unit_nml)

    open(newunit=unit_in, file=trim(path_in), status='old', action='read', &
         access='stream', form='unformatted', iostat=ios)
    if (ios /= 0) error stop 2
    open(newunit=unit_out, file=trim(path_out), status='replace', action='write', &
         access='stream', form='unformatted', iostat=ios)
    if (ios /= 0) error stop 2

    select case (trim(nome))
    case ('grid')
        call create_grid(lx, ly, nx, ny, grid, stat)
        if (stat == GRID_OK) then
            write(unit_out) grid%lx, grid%ly, grid%dx, grid%dy
            write(unit_out) grid%x_primary, grid%y_primary, grid%x_secondary, grid%y_secondary
            write(unit_out) real(grid%ip_x, dp), real(grid%im_x, dp), &
                            real(grid%ip_y, dp), real(grid%im_y, dp)
        end if
    case ('periodic_index')
        call periodic_index(indice, periodo, indice_periodico, stat)
        if (stat == GRID_OK) write(unit_out) real(indice_periodico, dp)
    case default
        ! Os demais componentes operam sobre campos da malha (nx, ny).
        call create_grid(lx, ly, nx, ny, grid, stat)
        if (stat /= GRID_OK) error stop 2
        call run_field_component()
    end select

    close(unit_in)
    close(unit_out)
    write(*, '(a, 1x, i0)') 'stat', stat
    if (stat == 0 .and. tempo_solver >= 0.0_dp) &
        write(*, '(a, 1x, es24.16)') 'tempo_solver_s', tempo_solver

contains

    !> Lê k campos (nx, ny) consecutivos da entrada em f(:, :, 1:k).
    subroutine read_fields(k)
        integer, intent(in) :: k

        allocate(f(nx, ny, k))
        read(unit_in, iostat=ios) f
        if (ios /= 0) error stop 2
    end subroutine read_fields

    !> Grava r(:, :, 1:k) se stat for nulo.
    subroutine write_results()
        if (stat == 0 .and. allocated(r)) write(unit_out) r
    end subroutine write_results

    subroutine run_field_component()
        select case (trim(nome))
        case ('derivative_x', 'derivative_y', 'laplacian')
            call read_fields(1)
            allocate(r(nx, ny, 1))
            if (trim(nome) == 'derivative_x') call derivative_x(f(:, :, 1), grid, r(:, :, 1), stat)
            if (trim(nome) == 'derivative_y') call derivative_y(f(:, :, 1), grid, r(:, :, 1), stat)
            if (trim(nome) == 'laplacian') call laplacian(f(:, :, 1), grid, r(:, :, 1), stat)
        case ('pressure_gradient')
            call read_fields(1)
            allocate(r(nx, ny, 2))
            call pressure_gradient(f(:, :, 1), grid, r(:, :, 1), r(:, :, 2), stat)
        case ('divergence')
            call read_fields(2)
            allocate(r(nx, ny, 1))
            call divergence(f(:, :, 1), f(:, :, 2), grid, r(:, :, 1), stat)
        case ('vorticity')
            call read_fields(2)
            allocate(r(nx, ny, 1))
            call vorticity(f(:, :, 1), f(:, :, 2), grid, r(:, :, 1), stat)
        case ('stable_time_step')
            allocate(r(1, 1, 1))
            call stable_time_step(grid, cfl, r(1, 1, 1), stat)
        case ('heat_explicit')
            ! Entrada: u0 e fonte. Saída: u após n_steps passos de Euler explícito.
            call read_fields(2)
            allocate(r(nx, ny, 1))
            r(:, :, 1) = f(:, :, 1)
            do step = 1, n_steps
                call heat_step(r(:, :, 1), f(:, :, 2), grid, dt, f(:, :, 1), stat)
                if (stat /= HEAT_OK) exit
                r(:, :, 1) = f(:, :, 1)
            end do
        case ('solve_adi')
            call read_fields(1)
            allocate(r(nx, ny, 1))
            call prepare_adi(grid, dt, kappa, adi, stat)
            if (stat == ADI_OK) call solve_adi(f(:, :, 1), adi, r(:, :, 1), stat)
        case ('heat_implicit')
            ! Entrada: u0 e fonte. Saída: u após n_steps passos de CN/ADI.
            call read_fields(2)
            allocate(r(nx, ny, 1))
            call prepare_adi(grid, dt, kappa, adi, stat)
            if (stat /= ADI_OK) return
            r(:, :, 1) = f(:, :, 1)
            do step = 1, n_steps
                call implicit_step(r(:, :, 1), f(:, :, 2), grid, dt, adi, kappa, f(:, :, 1), stat)
                if (stat /= IMPLICIT_OK) exit
                r(:, :, 1) = f(:, :, 1)
            end do
        case ('solve_heat')
            ! Saída: [iterações, epsilon, resíduo, parada (1 = tolerance)], u e
            ! o histórico completado com zeros até max_iter.
            call read_fields(2)
            if (residual_tol > 0.0_dp) then
                call solve_heat(f(:, :, 1), f(:, :, 2), grid, dt, tol, max_iter, kappa, heat, &
                                stat, residual_tol=residual_tol)
            else
                call solve_heat(f(:, :, 1), f(:, :, 2), grid, dt, tol, max_iter, kappa, heat, stat)
            end if
            if (stat == IMPLICIT_OK) then
                write(unit_out) real(heat%iterations, dp), heat%epsilon, &
                    heat%stationary_residual, merge(1.0_dp, 0.0_dp, heat%stop_reason == 'tolerance')
                write(unit_out) heat%u, heat%epsilon_history, &
                    [(0.0_dp, step = heat%iterations + 1, max_iter)]
            end if
        case ('numpy_sum')
            call read_fields(1)
            allocate(r(2, 1, 1))
            r(:, 1, 1) = [numpy_sum(f(:, :, 1)), numpy_mean(f(:, :, 1))]
            stat = 0
        case ('poisson_eigenvalues')
            allocate(r(nx, ny, 1))
            call prepare_poisson_fft(nx, ny, grid%dx, grid%dy, poisson, stat)
            if (stat == POISSON_OK) r(:, :, 1) = poisson%eigenvalues
        case ('fft2', 'ifft2')
            ! Entrada: partes real e imaginária. Saída: idem, transformadas.
            call read_fields(2)
            allocate(r(nx, ny, 2))
            call prepare_poisson_fft(nx, ny, grid%dx, grid%dy, poisson, stat)
            r = f
            if (trim(nome) == 'fft2') call fft2(r(:, :, 1), r(:, :, 2), poisson)
            if (trim(nome) == 'ifft2') call ifft2(r(:, :, 1), r(:, :, 2), poisson)
        case ('solve_poisson_fft')
            call read_fields(1)
            allocate(r(nx, ny, 1))
            call prepare_poisson_fft(nx, ny, grid%dx, grid%dy, poisson, stat)
            if (stat == POISSON_OK) call solve_poisson_fft(f(:, :, 1), poisson, r(:, :, 1), stat)
        case ('projection_rhs')
            call read_fields(2)
            allocate(r(nx, ny, 1))
            call projection_rhs(f(:, :, 1), f(:, :, 2), grid, dt, r(:, :, 1), stat)
        case ('project_velocity')
            ! Entrada: u*, v*, p. Saída: u, v, p corrigida e phi.
            call read_fields(3)
            allocate(r(nx, ny, 4))
            call prepare_poisson_fft(nx, ny, grid%dx, grid%dy, poisson, stat)
            if (stat == POISSON_OK) call project_velocity(f(:, :, 1), f(:, :, 2), f(:, :, 3), &
                grid, dt, re, poisson, r(:, :, 1), r(:, :, 2), r(:, :, 3), r(:, :, 4), stat)
        case ('convective_terms')
            call read_fields(2)
            allocate(r(nx, ny, 2))
            call convective_terms(f(:, :, 1), f(:, :, 2), grid, r(:, :, 1), r(:, :, 2), stat)
        case ('adams_bashforth')
            ! Entrada: H atual e, se historico = 1, H anterior.
            call read_fields(1 + historico)
            allocate(r(nx, ny, 1))
            if (historico == 1) then
                call adams_bashforth(f(:, :, 1), r(:, :, 1), stat, f(:, :, 2))
            else
                call adams_bashforth(f(:, :, 1), r(:, :, 1), stat)
            end if
        case ('predictor')
            ! Entrada: u, v, p e, se historico = 1, Hu e Hv anteriores.
            ! Saída: u*, v*, Hu e Hv atuais.
            call read_fields(3 + 2 * historico)
            allocate(r(nx, ny, 4))
            if (historico == 1) then
                call predictor(f(:, :, 1), f(:, :, 2), f(:, :, 3), grid, dt, re, r(:, :, 1), &
                               r(:, :, 2), r(:, :, 3), r(:, :, 4), stat, f(:, :, 4), f(:, :, 5))
            else
                call predictor(f(:, :, 1), f(:, :, 2), f(:, :, 3), grid, dt, re, r(:, :, 1), &
                               r(:, :, 2), r(:, :, 3), r(:, :, 4), stat)
            end if
        case ('solve_navier_stokes')
            ! Entrada: u0, v0, p0. Saída: u, v, p, Hu, Hv finais (Hu = Hv = 0 sem
            ! passos) e diagnosticos(13, 0:n_steps) na ordem DIAG_* (NaN em t = 0
            ! onde o Python registra None).
            call read_fields(3)
            if (snapshot_stride < 0 .or. ((snapshot_stride == 0) .neqv. (len_trim(snapshot_dir) == 0))) then
                stat = NS_ERR_PARAMETER
                return
            end if
            call system_clock(relogio_inicio, relogio_taxa)
            if (snapshot_stride > 0) then
                call solve_navier_stokes(f(:, :, 1), f(:, :, 2), f(:, :, 3), grid, dt, re, n_steps, &
                                         estado, diagnosticos, stat, snapshot_writer=write_snapshot)
            else
                call solve_navier_stokes(f(:, :, 1), f(:, :, 2), f(:, :, 3), grid, dt, re, n_steps, &
                                         estado, diagnosticos, stat)
            end if
            call system_clock(relogio_fim)
            tempo_solver = real(relogio_fim - relogio_inicio, dp) / real(relogio_taxa, dp)
            if (stat == NS_OK) then
                if (.not. estado%has_history) then
                    allocate(estado%hu(nx, ny), estado%hv(nx, ny))
                    estado%hu = 0.0_dp
                    estado%hv = 0.0_dp
                end if
                write(unit_out) estado%u, estado%v, estado%p, estado%hu, estado%hv, diagnosticos
            end if
        case ('convective_flux')
            call read_fields(3)
            allocate(r(nx, ny, 1))
            call convective_flux(f(:, :, 1), f(:, :, 2), f(:, :, 3), grid, r(:, :, 1), stat)
        case ('advance_scalar')
            ! Entrada: chi0, u0, v0 e, para cada passo n, as velocidades (u, v)
            ! já projetadas em t_n. Saída: chi, H_current, H_previous finais (zeros
            ! sem passos) e scalar_diagnostics(7, 0:n_steps) com a faixa de chi0.
            call read_fields(3 + 2 * n_steps)
            allocate(r(nx, ny, 3), diagnosticos(SCALAR_N_DIAGNOSTICS, 0:n_steps))
            r = 0.0_dp
            call prepare_passive_scalar(grid, dt, pe, adi, stat)
            if (stat == SCALAR_OK) call initial_scalar_state(f(:, :, 1), f(:, :, 2), f(:, :, 3), &
                                                             grid, escalar, stat)
            if (stat /= SCALAR_OK) return
            lower = minval(f(:, :, 1))
            upper = maxval(f(:, :, 1))
            call scalar_diagnostics(escalar%chi, grid, diagnosticos(:, 0), stat, [lower, upper])
            do step = 1, n_steps
                if (stat /= SCALAR_OK) return
                call advance_scalar(escalar, f(:, :, 2 + 2 * step), f(:, :, 3 + 2 * step), grid, &
                                    dt, pe, adi, escalar_novo, stat)
                if (stat /= SCALAR_OK) return
                escalar = escalar_novo
                call scalar_diagnostics(escalar%chi, grid, diagnosticos(:, step), stat, [lower, upper])
            end do
            if (stat /= SCALAR_OK) return
            r(:, :, 1) = escalar%chi
            r(:, :, 2) = escalar%h_current
            if (escalar%has_previous) r(:, :, 3) = escalar%h_previous
            write(unit_out) r, diagnosticos
            deallocate(r)
        case ('scalar_diagnostics')
            ! faixa = 1 passa (lower, upper) como initial_range.
            call read_fields(1)
            allocate(r(SCALAR_N_DIAGNOSTICS, 1, 1))
            if (faixa == 1) then
                call scalar_diagnostics(f(:, :, 1), grid, r(:, 1, 1), stat, [lower, upper])
            else
                call scalar_diagnostics(f(:, :, 1), grid, r(:, 1, 1), stat)
            end if
        case ('measure')
            ! Entrada: u, v. O estado recebe tempo e iteracao do namelist.
            call read_fields(2)
            allocate(r(MEASURE_N, 1, 1))
            allocate(estado%u, source=f(:, :, 1))
            allocate(estado%v, source=f(:, :, 2))
            estado%tempo = tempo
            estado%iteracao = iteracao
            call measure(estado, grid, dt, r(:, 1, 1), stat)
        case default
            write(*, '(a, 1x, a)') 'componente desconhecido:', trim(nome)
            error stop 2
        end select
        call write_results()
    end subroutine run_field_component

    !> Um marcador .ready só aparece depois de fechar o binário do frame.
    subroutine write_snapshot(current, current_grid, diag, snapshot_stat)
        type(ns_state), intent(in) :: current
        type(grid_type), intent(in) :: current_grid
        real(dp), intent(in) :: diag(:)
        integer, intent(out) :: snapshot_stat
        real(dp) :: omega(current_grid%nx, current_grid%ny)
        character(len=8) :: step_label
        character(len=1024) :: frame_path, ready_path
        integer :: frame_unit, ready_unit, io, close_io

        snapshot_stat = NS_OK
        if (current%iteracao /= 0 .and. mod(current%iteracao, snapshot_stride) /= 0 &
            .and. current%iteracao /= n_steps) return
        snapshot_stat = NS_ERR_SNAPSHOT
        call vorticity(current%u, current%v, current_grid, omega, io)
        if (io /= OPERATORS_OK) return
        write(step_label, '(i8.8)') current%iteracao
        frame_path = trim(snapshot_dir) // '/frame_' // step_label // '.bin'
        ready_path = trim(snapshot_dir) // '/frame_' // step_label // '.ready'
        open(newunit=frame_unit, file=trim(frame_path), status='replace', action='write', &
             access='stream', form='unformatted', iostat=io)
        if (io /= 0) return
        write(frame_unit, iostat=io) current%u, current%v, current%p, omega, diag
        close(frame_unit, iostat=close_io)
        if (io /= 0 .or. close_io /= 0) return
        open(newunit=ready_unit, file=trim(ready_path), status='replace', action='write', iostat=io)
        if (io /= 0) return
        close(ready_unit, iostat=io)
        if (io /= 0) return
        snapshot_stat = NS_OK
    end subroutine write_snapshot
end program run_component
