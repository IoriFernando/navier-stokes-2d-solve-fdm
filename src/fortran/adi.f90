! Preparação e aplicação da fatoração ADI em malha periódica (microetapa 10.7).
!
! Tradução de src/python/adi.py (Danaila et al., 2006, cap. 12, eqs.
! 12.33-12.36). O incremento de Crank-Nicolson fatorado satisfaz
!   (I - beta_x delta_xx)(I - beta_y delta_yy) delta_u = rhs,
!   beta = kappa dt / h^2 em cada direção (h = dx ou dy),
! em que cada fator é um sistema tridiagonal cíclico com vizinhos -beta e
! diagonal 1 + 2 beta, resolvido pelo Thomas periódico (microetapa 10.3).
module adi_mod
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    use grid_mod, only: grid_type
    use linear_solvers_mod, only: cyclic_factors, prepare_cyclic_thomas, &
                                  solve_cyclic_thomas_batch, THOMAS_OK
    implicit none
    private

    !> Códigos de stat (correspondem aos ValueError de adi.py).
    integer, parameter, public :: ADI_OK = 0
    integer, parameter, public :: ADI_ERR_DIMENSION = 1     ! RHS com forma diferente da preparada
    integer, parameter, public :: ADI_ERR_NONFINITE = 2     ! RHS não finito
    integer, parameter, public :: ADI_ERR_TIME_STEP = 3     ! dt não positivo ou não finito
    integer, parameter, public :: ADI_ERR_DIFFUSIVITY = 4   ! kappa negativo ou não finito
    integer, parameter, public :: ADI_ERR_SPACING = 5       ! dx ou dy não positivos
    integer, parameter, public :: ADI_ERR_COEFFICIENTS = 6  ! beta ou 1 + 3 beta fora da faixa
    integer, parameter, public :: ADI_ERR_SOLVE = 7         ! falha do Thomas periódico

    !> Equivalente a PreparedAdi: sistemas (x, y) e os parâmetros que os definem.
    type, public :: adi_type
        type(cyclic_factors) :: system_x, system_y
        integer :: nx = 0, ny = 0
        real(dp) :: dx = 0.0_dp, dy = 0.0_dp, dt = 0.0_dp, kappa = 0.0_dp
    end type adi_type

    public :: prepare_adi, solve_adi, adi_matches

contains

    !> Prepara os sistemas na ordem (x, y); nx = 0 indica preparação inválida.
    subroutine prepare_adi(grid, dt, kappa, prepared, stat)
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt, kappa
        type(adi_type), intent(out) :: prepared
        integer, intent(out) :: stat

        if (.not. ieee_is_finite(dt)) then
            stat = ADI_ERR_TIME_STEP
            return
        end if
        if (.not. dt > 0.0_dp) then
            stat = ADI_ERR_TIME_STEP
            return
        end if
        if (.not. ieee_is_finite(kappa)) then
            stat = ADI_ERR_DIFFUSIVITY
            return
        end if
        if (kappa < 0.0_dp) then
            stat = ADI_ERR_DIFFUSIVITY
            return
        end if
        if (.not. (ieee_is_finite(grid%dx) .and. ieee_is_finite(grid%dy))) then
            stat = ADI_ERR_SPACING
            return
        end if
        if (.not. (grid%dx > 0.0_dp .and. grid%dy > 0.0_dp)) then
            stat = ADI_ERR_SPACING
            return
        end if

        call prepare_direction(grid%nx, grid%dx, dt, kappa, prepared%system_x, stat)
        if (stat /= ADI_OK) return
        call prepare_direction(grid%ny, grid%dy, dt, kappa, prepared%system_y, stat)
        if (stat /= ADI_OK) return
        prepared%dx = grid%dx
        prepared%dy = grid%dy
        prepared%dt = dt
        prepared%kappa = kappa
        prepared%nx = grid%nx
        prepared%ny = grid%ny
    end subroutine prepare_adi

    !> Sistema cíclico de uma direção: vizinhos -beta e diagonal 1 + 2 beta.
    subroutine prepare_direction(n, spacing, dt, kappa, system, stat)
        integer, intent(in) :: n
        real(dp), intent(in) :: spacing, dt, kappa
        type(cyclic_factors), intent(out) :: system
        integer, intent(out) :: stat
        real(dp) :: mantissa, beta, center
        real(dp), allocatable :: neighbors(:), diagonal(:)
        integer :: exponent_sum, stat_thomas

        ! Separar mantissas e expoentes (frexp/ldexp do Python) evita que
        ! kappa*dt ou spacing**2 excedam a faixa quando beta é representável.
        ! fraction e exponent seguem a convenção de frexp: mantissa em [0,5; 1).
        mantissa = fraction(kappa) * fraction(dt) / (fraction(spacing) * fraction(spacing))
        exponent_sum = exponent(kappa) + exponent(dt) - 2 * exponent(spacing) - 1
        stat = ADI_ERR_COEFFICIENTS
        ! ldexp levanta OverflowError se mantissa * 2**exponent_sum >= 2**maxexponent.
        if (mantissa > 0.0_dp) then
            if (exponent(mantissa) + exponent_sum > maxexponent(mantissa)) return
        end if
        beta = scale(mantissa, exponent_sum)
        ! O Python exige 1 + 2 beta + beta finito (a correção periódica soma
        ! beta à diagonal nas extremidades). O teste é feito com as metades,
        ! que são exatas, para não interromper o perfil Debug por estouro.
        if (beta > huge(beta) / 2) return
        if ((0.5_dp + beta) + 0.5_dp * beta > huge(beta) / 2) return
        center = 1 + 2 * beta

        allocate(neighbors(n), diagonal(n))
        neighbors = -beta
        diagonal = center
        call prepare_cyclic_thomas(neighbors, diagonal, neighbors, system, stat_thomas)
        stat = ADI_OK
        if (stat_thomas /= THOMAS_OK) stat = ADI_ERR_SOLVE
    end subroutine prepare_direction

    !> Indica se a preparação corresponde à malha, dt e kappa (como no Python).
    logical function adi_matches(prepared, grid, dt, kappa)
        type(adi_type), intent(in) :: prepared
        type(grid_type), intent(in) :: grid
        real(dp), intent(in) :: dt, kappa

        adi_matches = prepared%nx == grid%nx .and. prepared%ny == grid%ny .and. prepared%nx > 0
        if (adi_matches) adi_matches = same_value(prepared%dx, grid%dx) .and. &
            same_value(prepared%dy, grid%dy) .and. same_value(prepared%dt, dt) .and. &
            same_value(prepared%kappa, kappa)
    end function adi_matches

    !> Igualdade de valores finitos sem o aviso -Wcompare-reals.
    logical function same_value(a, b)
        real(dp), intent(in) :: a, b

        same_value = .not. (a < b .or. a > b)
    end function same_value

    !> Resolve A_x A_y delta = rhs: varredura em x por colunas e depois em y.
    subroutine solve_adi(rhs, prepared, delta, stat)
        real(dp), intent(in) :: rhs(:, :)
        type(adi_type), intent(in) :: prepared
        real(dp), intent(out) :: delta(:, :)
        integer, intent(out) :: stat
        real(dp), allocatable :: w(:, :), wt(:, :), deltat(:, :)
        integer :: stat_thomas

        if (prepared%nx < 3 .or. size(rhs, 1) /= prepared%nx .or. size(rhs, 2) /= prepared%ny &
            .or. any(shape(delta) /= shape(rhs))) then
            stat = ADI_ERR_DIMENSION
            return
        end if
        if (.not. all(ieee_is_finite(rhs))) then
            stat = ADI_ERR_NONFINITE
            return
        end if
        allocate(w(prepared%nx, prepared%ny))
        call solve_cyclic_thomas_batch(prepared%system_x, rhs, w, stat_thomas)
        if (stat_thomas /= THOMAS_OK) then
            stat = ADI_ERR_SOLVE
            return
        end if
        ! Em y, cada linha de w passa a ser uma coluna do lote, como w.T no Python.
        wt = transpose(w)
        allocate(deltat(prepared%ny, prepared%nx))
        call solve_cyclic_thomas_batch(prepared%system_y, wt, deltat, stat_thomas)
        if (stat_thomas /= THOMAS_OK) then
            stat = ADI_ERR_SOLVE
            return
        end if
        delta = transpose(deltat)
        stat = ADI_OK
    end subroutine solve_adi

end module adi_mod
