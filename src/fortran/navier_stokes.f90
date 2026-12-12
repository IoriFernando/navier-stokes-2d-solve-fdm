! Integração a passo constante de Navier-Stokes na malha periódica (microetapa 10.11).
!
! Tradução de src/python/navier_stokes.py: preparação do ADI e do Poisson FFT2,
! avanço pelos passos A-E do Algoritmo 12.1 (Danaila et al., 2006, cap. 12),
! pressão de média nula e diagnósticos escalares por instante.
!
! Os blocos np.errstate(over/invalid/divide="raise") do Python correspondem a
! regiões em que a interrupção IEEE é desligada e os sinalizadores de overflow,
! operação inválida e divisão por zero são consultados ao final: qualquer um
! deles produz stat de erro, como o FloatingPointError do Python. O estado IEEE
! anterior é restaurado em seguida, de modo que o perfil Debug continua
! interrompendo fora dessas regiões.
module navier_stokes_mod
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite, ieee_value, ieee_quiet_nan
    use, intrinsic :: ieee_exceptions, only: ieee_status_type, ieee_get_status, &
        ieee_set_status, ieee_set_halting_mode, ieee_set_flag, ieee_get_flag, &
        ieee_overflow, ieee_invalid, ieee_divide_by_zero, ieee_support_halting
    use precision_mod, only: dp
    use grid_mod, only: grid_type
    use operators_mod, only: divergence, laplacian, check_scalar_field, OPERATORS_OK
    use reductions_mod, only: numpy_sum, numpy_mean
    use adi_mod, only: adi_type, prepare_adi, ADI_OK
    use poisson_fft_mod, only: poisson_fft_type, prepare_poisson_fft, POISSON_OK
    use predictor_mod, only: predictor, PREDICTOR_OK
    use projection_mod, only: project_velocity, positive_scalar, PROJECTION_OK
    implicit none
    private

    !> Códigos de stat (correspondem aos erros de navier_stokes.py).
    integer, parameter, public :: NS_OK = 0
    integer, parameter, public :: NS_ERR_PARAMETER = 1    ! dt, Re ou número de passos inválidos
    integer, parameter, public :: NS_ERR_GRID = 2         ! nx, ny < 3 ou espaçamento inválido
    integer, parameter, public :: NS_ERR_FIELD = 3        ! forma ou valores dos campos iniciais
    integer, parameter, public :: NS_ERR_DIVERGENCE = 4   ! divergência inicial acima de 1e-12
    integer, parameter, public :: NS_ERR_PREPARE = 5      ! falha ao preparar ADI ou Poisson
    integer, parameter, public :: NS_ERR_PREDICTOR = 6    ! falha do preditor
    integer, parameter, public :: NS_ERR_PROJECTION = 7   ! falha da projeção
    integer, parameter, public :: NS_ERR_OVERFLOW = 8     ! exceção IEEE ou valor não finito
    integer, parameter, public :: NS_ERR_SNAPSHOT = 9     ! falha na saída opcional de snapshots

    !> Diagnósticos por instante, na ordem do dicionário de _diagnostics.
    integer, parameter, public :: NS_N_DIAGNOSTICS = 13
    integer, parameter, public :: DIAG_ITERACAO = 1, DIAG_TEMPO = 2, &
        DIAG_DIVERGENCIA_INTERMEDIARIA = 3, DIAG_RESIDUO_POISSON = 4, &
        DIAG_DIVERGENCIA_MAX = 5, DIAG_DIVERGENCIA_NORMALIZADA = 6, &
        DIAG_ENERGIA_CINETICA = 7, DIAG_MOMENTO_X = 8, DIAG_MOMENTO_Y = 9, &
        DIAG_CFL = 10, DIAG_PRESSAO_MEDIA = 11, DIAG_U_MAX = 12, DIAG_V_MAX = 13

    !> Limite da divergência inicial normalizada (_DIVERGENCIA_INICIAL_MAX).
    real(dp), parameter, public :: DIVERGENCIA_INICIAL_MAX = 1.0e-12_dp

    !> Estado do Python: u, v, p, Hu_anterior, Hv_anterior, tempo e iteracao.
    !> Sem histórico (None no Python), has_history é falso. Os campos
    !> divergencia_intermediaria e residuo_poisson são NaN no estado inicial.
    type, public :: ns_state
        real(dp), allocatable :: u(:, :), v(:, :), p(:, :), hu(:, :), hv(:, :)
        logical :: has_history = .false.
        real(dp) :: tempo = 0.0_dp
        integer :: iteracao = 0
        real(dp) :: divergencia_intermediaria = 0.0_dp, residuo_poisson = 0.0_dp
    end type ns_state

    !> Par (ADI, Poisson FFT2) retornado por prepare_navier_stokes.
    type, public :: ns_prepared
        type(adi_type) :: adi
        type(poisson_fft_type) :: poisson
    end type ns_prepared

    abstract interface
        subroutine ns_snapshot_writer(estado, grid, diag, stat)
            import :: ns_state, grid_type, dp
            type(ns_state), intent(in) :: estado
            type(grid_type), intent(in) :: grid
            real(dp), intent(in) :: diag(:)
            integer, intent(out) :: stat
        end subroutine ns_snapshot_writer
    end interface

    public :: prepare_navier_stokes, zero_mean, advance_step, ns_diagnostics, &
              solve_navier_stokes
    ! Também usadas pelo escalar passivo e pelos diagnósticos dos casos (10.12).
    public :: begin_raise_region, end_raise_region

contains

    !> Prepara, na ordem do Python, o Poisson FFT2 e o ADI com kappa = 1/Re.
    subroutine prepare_navier_stokes(grid, dt, re, prepared, stat)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt, re
        type(ns_prepared), intent(out) :: prepared
        integer, intent(out) :: stat
        type(ieee_status_type) :: saved
        real(dp) :: kappa
        integer :: stat_inner
        logical :: raised

        stat = NS_ERR_PARAMETER
        if (.not. (positive_scalar(dt) .and. positive_scalar(re))) return
        stat = NS_ERR_PREPARE
        call prepare_poisson_fft(grid%nx, grid%ny, grid%dx, grid%dy, prepared%poisson, stat_inner)
        if (stat_inner /= POISSON_OK) return
        ! np.errstate(over="raise") em 1/Re: Re subnormal produz overflow.
        call begin_raise_region(saved)
        kappa = 1.0_dp / re
        call end_raise_region(saved, raised)
        if (raised) then
            stat = NS_ERR_OVERFLOW
            return
        end if
        call prepare_adi(grid, dt, kappa, prepared%adi, stat_inner)
        if (stat_inner /= ADI_OK) return
        stat = NS_OK
    end subroutine prepare_navier_stokes

    !> p - scale * mean(p / scale), com scale = max|p| (zero se p for nulo).
    !> A média é a soma pairwise do NumPy (reductions_mod).
    subroutine zero_mean(p, result)
        real(dp), intent(in) :: p(:, :)
        real(dp), intent(out) :: result(:, :)
        real(dp) :: scale, mean

        scale = maxval(abs(p))
        mean = 0.0_dp
        if (scale > 0.0_dp) mean = scale * numpy_mean(p / scale)
        result = p - mean
    end subroutine zero_mean

    !> Passos A-E e pressão de média nula. O estado de entrada é preservado.
    !> Em caso de erro, novo não tem significado.
    subroutine advance_step(estado, grid, dt, re, prepared, novo, stat)
        type(ns_state), intent(in) :: estado
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt, re
        type(ns_prepared), intent(in) :: prepared
        type(ns_state), intent(out) :: novo
        integer, intent(out) :: stat
        real(dp), allocatable :: u_star(:, :), v_star(:, :), div_star(:, :), p_corrigida(:, :)
        real(dp), allocatable :: phi(:, :), lap_phi(:, :)
        type(ieee_status_type) :: saved
        real(dp) :: residuo, tempo
        integer :: nx, ny, stat_inner
        logical :: raised

        stat = NS_ERR_PARAMETER
        if (.not. positive_scalar(dt)) return
        residuo = 0.0_dp
        tempo = 0.0_dp
        nx = grid%nx
        ny = grid%ny
        allocate(u_star(nx, ny), v_star(nx, ny), div_star(nx, ny), p_corrigida(nx, ny), &
                 phi(nx, ny), lap_phi(nx, ny), novo%u(nx, ny), novo%v(nx, ny), &
                 novo%p(nx, ny), novo%hu(nx, ny), novo%hv(nx, ny))

        ! O preditor Python também roda sob np.errstate(..., "raise"): a região
        ! IEEE cobre os passos A-E, e um overflow no preditor vira stat de erro
        ! nos dois perfis, em vez de interromper o perfil Debug.
        stat = NS_ERR_PREDICTOR
        call begin_raise_region(saved)
        if (estado%has_history) then
            call predictor(estado%u, estado%v, estado%p, grid, dt, re, u_star, v_star, &
                           novo%hu, novo%hv, stat_inner, hu_anterior=estado%hu, &
                           hv_anterior=estado%hv, prepared=prepared%adi)
        else
            call predictor(estado%u, estado%v, estado%p, grid, dt, re, u_star, v_star, &
                           novo%hu, novo%hv, stat_inner, prepared=prepared%adi)
        end if
        if (stat_inner == PREDICTOR_OK) then
            stat = NS_ERR_OVERFLOW
            call divergence(u_star, v_star, grid, div_star, stat_inner)
            if (stat_inner == OPERATORS_OK) then
                call project_velocity(u_star, v_star, estado%p, grid, dt, re, prepared%poisson, &
                                      novo%u, novo%v, p_corrigida, phi, stat_inner)
                if (stat_inner /= PROJECTION_OK) stat = NS_ERR_PROJECTION
            end if
            if (stat == NS_ERR_OVERFLOW .and. stat_inner == OPERATORS_OK) then
                call laplacian(phi, grid, lap_phi, stat_inner)
                residuo = maxval(abs(div_star / dt - lap_phi))
                call zero_mean(p_corrigida, novo%p)
                tempo = estado%tempo + dt
            end if
        end if
        call end_raise_region(saved, raised)
        if (stat /= NS_ERR_OVERFLOW) return
        if (raised .or. stat_inner /= OPERATORS_OK) return
        if (.not. (ieee_is_finite(tempo) .and. ieee_is_finite(residuo))) return
        if (.not. (all(ieee_is_finite(novo%u)) .and. all(ieee_is_finite(novo%v)) &
                   .and. all(ieee_is_finite(novo%p)) .and. all(ieee_is_finite(novo%hu)) &
                   .and. all(ieee_is_finite(novo%hv)))) return

        novo%has_history = .true.
        novo%tempo = tempo
        novo%iteracao = estado%iteracao + 1
        novo%divergencia_intermediaria = maxval(abs(div_star))
        novo%residuo_poisson = residuo
        stat = NS_OK
    end subroutine advance_step

    !> Diagnósticos escalares do estado (ver DIAG_*), na ordem de _diagnostics.
    subroutine ns_diagnostics(estado, grid, dt, diag, stat)
        type(ns_state), intent(in) :: estado
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt
        real(dp), intent(out) :: diag(NS_N_DIAGNOSTICS)
        integer, intent(out) :: stat
        real(dp), allocatable :: div(:, :)
        type(ieee_status_type) :: saved
        real(dp) :: area, u_max, v_max, scale, div_max
        integer :: stat_inner
        logical :: raised

        allocate(div(grid%nx, grid%ny))
        diag = 0.0_dp
        call begin_raise_region(saved)
        area = grid%dx * grid%dy
        u_max = maxval(abs(estado%u))
        v_max = maxval(abs(estado%v))
        scale = u_max / grid%dx + v_max / grid%dy
        call divergence(estado%u, estado%v, grid, div, stat_inner)
        if (stat_inner == OPERATORS_OK) then
            div_max = maxval(abs(div))
            diag(DIAG_DIVERGENCIA_MAX) = div_max
            diag(DIAG_DIVERGENCIA_NORMALIZADA) = div_max
            if (scale > 0.0_dp) diag(DIAG_DIVERGENCIA_NORMALIZADA) = div_max / scale
            ! 0.5 * area * np.sum(u**2 + v**2) é avaliado como (0.5 * area) * soma.
            diag(DIAG_ENERGIA_CINETICA) = (0.5_dp * area) * numpy_sum(estado%u**2 + estado%v**2)
            diag(DIAG_MOMENTO_X) = area * numpy_sum(estado%u)
            diag(DIAG_MOMENTO_Y) = area * numpy_sum(estado%v)
            diag(DIAG_CFL) = dt * scale
            diag(DIAG_PRESSAO_MEDIA) = numpy_mean(estado%p)
            diag(DIAG_U_MAX) = u_max
            diag(DIAG_V_MAX) = v_max
        end if
        call end_raise_region(saved, raised)
        stat = NS_ERR_OVERFLOW
        if (raised .or. stat_inner /= OPERATORS_OK) return
        if (.not. all(ieee_is_finite(diag(DIAG_DIVERGENCIA_MAX:)))) return

        diag(DIAG_ITERACAO) = real(estado%iteracao, dp)
        diag(DIAG_TEMPO) = estado%tempo
        diag(DIAG_DIVERGENCIA_INTERMEDIARIA) = estado%divergencia_intermediaria
        diag(DIAG_RESIDUO_POISSON) = estado%residuo_poisson
        stat = NS_OK
    end subroutine ns_diagnostics

    !> Estado final e diagnosticos(:, 0:n_steps) após n_steps a passo constante.
    !> A divergência inicial normalizada deve ser de até 1e-12 e a pressão é
    !> centrada desde o estado inicial. Com zero passos, retorna o estado inicial.
    subroutine solve_navier_stokes(u0, v0, p0, grid, dt, re, n_steps, estado, diagnosticos, stat, snapshot_writer)
        real(dp), intent(in) :: u0(:, :), v0(:, :), p0(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt, re
        integer, intent(in) :: n_steps
        type(ns_state), intent(out) :: estado
        real(dp), allocatable, intent(out) :: diagnosticos(:, :)
        integer, intent(out) :: stat
        procedure(ns_snapshot_writer), optional :: snapshot_writer
        type(ns_prepared) :: prepared
        type(ns_state) :: novo
        type(ieee_status_type) :: saved
        integer :: n, stat_inner
        logical :: raised

        stat = NS_ERR_PARAMETER
        if (.not. (positive_scalar(dt) .and. positive_scalar(re)) .or. n_steps < 0) return
        stat = NS_ERR_GRID
        if (grid%nx < 3 .or. grid%ny < 3) return
        if (.not. (positive_scalar(grid%dx) .and. positive_scalar(grid%dy))) return
        stat = NS_ERR_FIELD
        call check_scalar_field(u0, grid, stat_inner)
        if (stat_inner == OPERATORS_OK) call check_scalar_field(v0, grid, stat_inner)
        if (stat_inner == OPERATORS_OK) call check_scalar_field(p0, grid, stat_inner)
        if (stat_inner /= OPERATORS_OK) return

        allocate(estado%u, source=u0)
        allocate(estado%v, source=v0)
        allocate(estado%p(grid%nx, grid%ny))
        call begin_raise_region(saved)
        call zero_mean(p0, estado%p)
        call end_raise_region(saved, raised)
        stat = NS_ERR_OVERFLOW
        if (raised) return
        estado%has_history = .false.
        estado%tempo = 0.0_dp
        estado%iteracao = 0
        estado%divergencia_intermediaria = ieee_value(1.0_dp, ieee_quiet_nan)
        estado%residuo_poisson = ieee_value(1.0_dp, ieee_quiet_nan)

        allocate(diagnosticos(NS_N_DIAGNOSTICS, 0:n_steps))
        call ns_diagnostics(estado, grid, dt, diagnosticos(:, 0), stat)
        if (stat /= NS_OK) return
        stat = NS_ERR_DIVERGENCE
        if (diagnosticos(DIAG_DIVERGENCIA_NORMALIZADA, 0) > DIVERGENCIA_INICIAL_MAX) return
        stat = NS_OK
        if (present(snapshot_writer)) then
            call snapshot_writer(estado, grid, diagnosticos(:, 0), stat)
            if (stat /= NS_OK) return
        end if
        if (n_steps == 0) return

        call prepare_navier_stokes(grid, dt, re, prepared, stat)
        if (stat /= NS_OK) return
        do n = 1, n_steps
            call advance_step(estado, grid, dt, re, prepared, novo, stat)
            if (stat /= NS_OK) return
            call ns_diagnostics(novo, grid, dt, diagnosticos(:, n), stat)
            if (stat /= NS_OK) return
            estado = novo
            if (present(snapshot_writer)) then
                call snapshot_writer(estado, grid, diagnosticos(:, n), stat)
                if (stat /= NS_OK) return
            end if
        end do
    end subroutine solve_navier_stokes

    !> Início de um bloco np.errstate(..., "raise"): salva o estado IEEE, zera
    !> os sinalizadores e desliga a interrupção nas três exceções.
    subroutine begin_raise_region(saved)
        type(ieee_status_type), intent(out) :: saved

        call ieee_get_status(saved)
        call ieee_set_flag([ieee_overflow, ieee_invalid, ieee_divide_by_zero], .false.)
        if (ieee_support_halting(ieee_overflow)) call ieee_set_halting_mode(ieee_overflow, .false.)
        if (ieee_support_halting(ieee_invalid)) call ieee_set_halting_mode(ieee_invalid, .false.)
        if (ieee_support_halting(ieee_divide_by_zero)) &
            call ieee_set_halting_mode(ieee_divide_by_zero, .false.)
    end subroutine begin_raise_region

    !> Fim do bloco: informa se alguma das três exceções ocorreu e restaura o estado.
    subroutine end_raise_region(saved, raised)
        type(ieee_status_type), intent(in) :: saved
        logical, intent(out) :: raised
        logical :: flags(3)

        call ieee_get_flag([ieee_overflow, ieee_invalid, ieee_divide_by_zero], flags)
        raised = any(flags)
        call ieee_set_status(saved)
    end subroutine end_raise_region

end module navier_stokes_mod
