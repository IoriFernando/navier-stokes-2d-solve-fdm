! Algoritmos de Thomas convencional e periódico (microetapa 10.3).
!
! Tradução de src/python/thomas.py, segundo Danaila et al. (2006), cap. 12,
! Algoritmos 12.5 e 12.6 (pp. 268-270). Convenções iguais às do Python:
!   - convencional: a(n-1) subdiagonal, b(n) diagonal e c(n-1) superdiagonal;
!   - periódico: a, b e c com n elementos; a(1) é o canto superior direito
!     M(1,n) e c(n) é o canto inferior esquerdo M(n,1), com n >= 3.
! As diagonais são reais; o lado direito pode ser real ou complexo. Um lado
! direito complexo é resolvido como duas colunas reais (parte real e parte
! imaginária) com os mesmos fatores, como em thomas.py, o que evita a divisão
! complexa por pivô real. As entradas têm intent(in) e nunca são alteradas.
!
! Erros não interrompem o programa: cada rotina devolve stat (THOMAS_OK = 0
! em caso de sucesso), conforme a decisão da microetapa 10.1. Custo O(n) em
! tempo e memória auxiliar; nenhuma matriz densa é formada.
module linear_solvers_mod
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    implicit none
    private

    !> Códigos de stat (correspondem às exceções de thomas.py).
    integer, parameter, public :: THOMAS_OK = 0
    integer, parameter, public :: THOMAS_ERR_DIMENSION = 1     ! ValueError: dimensões
    integer, parameter, public :: THOMAS_ERR_NONFINITE = 2     ! ValueError: entrada não finita
    integer, parameter, public :: THOMAS_ERR_PIVOT = 3         ! ZeroDivisionError: pivô
    integer, parameter, public :: THOMAS_ERR_DENOMINATOR = 4   ! ZeroDivisionError: correção periódica
    integer, parameter, public :: THOMAS_ERR_OVERFLOW = 5      ! FloatingPointError: resultado não finito

    !> Pivô aceito se |p_i| > PIVOT_TOLERANCE * escala da linha i (thomas.py).
    real(dp), parameter :: PIVOT_TOLERANCE = 1.0e-12_dp
    !> Correção periódica aceita se |1 + z_1 + z_n| >= DENOMINATOR_TOLERANCE.
    real(dp), parameter :: DENOMINATOR_TOLERANCE = 1.0e-12_dp

    !> Fatoração de Thomas: multiplicadores a_i/p_(i-1), pivôs p_i e superdiagonal.
    type, public :: tridiagonal_factors
        integer :: n = 0
        real(dp), allocatable :: multipliers(:)
        real(dp), allocatable :: pivots(:)
        real(dp), allocatable :: upper(:)
    end type tridiagonal_factors

    !> Fatoração de M* = M - v w^T, solução z de M* z = v e 1 + z_1 + z_n.
    type, public :: cyclic_factors
        type(tridiagonal_factors) :: factors
        real(dp), allocatable :: z(:)
        real(dp) :: denominator = 0.0_dp
    end type cyclic_factors

    public :: prepare_thomas, prepare_cyclic_thomas
    public :: thomas, solve_thomas, cyclic_thomas, solve_cyclic_thomas
    public :: solve_cyclic_thomas_batch

    interface thomas
        module procedure thomas_real, thomas_complex
    end interface thomas

    interface solve_thomas
        module procedure solve_thomas_real, solve_thomas_complex
    end interface solve_thomas

    interface cyclic_thomas
        module procedure cyclic_thomas_real, cyclic_thomas_complex
    end interface cyclic_thomas

    interface solve_cyclic_thomas
        module procedure solve_cyclic_thomas_real, solve_cyclic_thomas_complex
    end interface solve_cyclic_thomas

    interface solve_cyclic_thomas_batch
        module procedure solve_cyclic_thomas_batch_real, solve_cyclic_thomas_batch_complex
    end interface solve_cyclic_thomas_batch

contains

    ! ------------------------------------------------------------------
    ! Thomas convencional (Algoritmo 12.5)
    ! ------------------------------------------------------------------

    !> Prepara as diagonais a(n-1), b(n), c(n-1) para vários lados direitos.
    subroutine prepare_thomas(a, b, c, factors, stat)
        real(dp), intent(in) :: a(:), b(:), c(:)
        type(tridiagonal_factors), intent(out) :: factors
        integer, intent(out) :: stat
        integer :: n

        n = size(b)
        if (n < 1) then
            stat = THOMAS_ERR_DIMENSION
            return
        end if
        if (size(a) /= n - 1 .or. size(c) /= n - 1) then
            stat = THOMAS_ERR_DIMENSION
            return
        end if
        if (.not. (all(ieee_is_finite(a)) .and. all(ieee_is_finite(b)) &
                   .and. all(ieee_is_finite(c)))) then
            stat = THOMAS_ERR_NONFINITE
            return
        end if
        call factor_tridiagonal(a, b, c, factors, stat)
    end subroutine prepare_thomas

    !> Eliminação direta: pivôs p_i = b_i - (a_i/p_(i-1)) c_(i-1).
    subroutine factor_tridiagonal(a, b, c, factors, stat)
        real(dp), intent(in) :: a(:), b(:), c(:)
        type(tridiagonal_factors), intent(out) :: factors
        integer, intent(out) :: stat
        real(dp) :: row_scale(size(b))
        integer :: i, n

        n = size(b)
        ! A escala de cada linha usa os coeficientes originais, como em thomas.py.
        row_scale = abs(b)
        do i = 2, n
            row_scale(i) = max(row_scale(i), abs(a(i - 1)))
        end do
        do i = 1, n - 1
            row_scale(i) = max(row_scale(i), abs(c(i)))
        end do

        ! factors%n permanece 0 até o fim: uma fatoração falha não é utilizável.
        allocate(factors%multipliers(n - 1), factors%pivots(n), factors%upper(n - 1))
        factors%pivots = b
        factors%upper = c
        do i = 2, n
            if (abs(factors%pivots(i - 1)) <= PIVOT_TOLERANCE * row_scale(i - 1)) then
                stat = THOMAS_ERR_PIVOT
                return
            end if
            factors%multipliers(i - 1) = a(i - 1) / factors%pivots(i - 1)
            factors%pivots(i) = factors%pivots(i) - factors%multipliers(i - 1) * c(i - 1)
        end do
        if (abs(factors%pivots(n)) <= PIVOT_TOLERANCE * row_scale(n)) then
            stat = THOMAS_ERR_PIVOT
            return
        end if
        if (.not. (all(ieee_is_finite(factors%multipliers)) &
                   .and. all(ieee_is_finite(factors%pivots)))) then
            stat = THOMAS_ERR_OVERFLOW
            return
        end if
        factors%n = n
        stat = THOMAS_OK
    end subroutine factor_tridiagonal

    !> Substituições direta e regressiva para um lado direito real já validado.
    subroutine substitute(factors, d, x)
        type(tridiagonal_factors), intent(in) :: factors
        real(dp), intent(in) :: d(:)
        real(dp), intent(out) :: x(:)
        integer :: i, n

        n = factors%n
        x = d
        do i = 2, n
            x(i) = x(i) - factors%multipliers(i - 1) * x(i - 1)
        end do
        x(n) = x(n) / factors%pivots(n)
        do i = n - 1, 1, -1
            x(i) = (x(i) - factors%upper(i) * x(i + 1)) / factors%pivots(i)
        end do
    end subroutine substitute

    !> Verifica preparação, dimensões e finitude de um lado direito real.
    subroutine check_rhs(n_prepared, d, n_x, stat)
        integer, intent(in) :: n_prepared
        real(dp), intent(in) :: d(:)
        integer, intent(in) :: n_x
        integer, intent(out) :: stat

        stat = THOMAS_OK
        if (n_prepared < 1 .or. size(d) /= n_prepared .or. n_x /= n_prepared) then
            stat = THOMAS_ERR_DIMENSION
        else if (.not. all(ieee_is_finite(d))) then
            stat = THOMAS_ERR_NONFINITE
        end if
    end subroutine check_rhs

    subroutine solve_thomas_real(factors, d, x, stat)
        type(tridiagonal_factors), intent(in) :: factors
        real(dp), intent(in) :: d(:)
        real(dp), intent(out) :: x(:)
        integer, intent(out) :: stat

        call check_rhs(factors%n, d, size(x), stat)
        if (stat /= THOMAS_OK) return
        call substitute(factors, d, x)
        if (.not. all(ieee_is_finite(x))) stat = THOMAS_ERR_OVERFLOW
    end subroutine solve_thomas_real

    subroutine solve_thomas_complex(factors, d, x, stat)
        type(tridiagonal_factors), intent(in) :: factors
        complex(dp), intent(in) :: d(:)
        complex(dp), intent(out) :: x(:)
        integer, intent(out) :: stat
        real(dp) :: x_re(size(d)), x_im(size(d))

        ! Mesmos fatores aplicados às partes real e imaginária.
        call check_rhs(factors%n, real(d, dp), size(x), stat)
        if (stat == THOMAS_OK) call check_rhs(factors%n, aimag(d), size(x), stat)
        if (stat /= THOMAS_OK) return
        call substitute(factors, real(d, dp), x_re)
        call substitute(factors, aimag(d), x_im)
        if (.not. (all(ieee_is_finite(x_re)) .and. all(ieee_is_finite(x_im)))) then
            stat = THOMAS_ERR_OVERFLOW
            return
        end if
        x = cmplx(x_re, x_im, kind=dp)
    end subroutine solve_thomas_complex

    subroutine thomas_real(a, b, c, d, x, stat)
        real(dp), intent(in) :: a(:), b(:), c(:), d(:)
        real(dp), intent(out) :: x(:)
        integer, intent(out) :: stat
        type(tridiagonal_factors) :: factors

        call prepare_checked(a, b, c, size(d), factors, stat)
        if (stat /= THOMAS_OK) return
        call solve_thomas_real(factors, d, x, stat)
    end subroutine thomas_real

    subroutine thomas_complex(a, b, c, d, x, stat)
        real(dp), intent(in) :: a(:), b(:), c(:)
        complex(dp), intent(in) :: d(:)
        complex(dp), intent(out) :: x(:)
        integer, intent(out) :: stat
        type(tridiagonal_factors) :: factors

        call prepare_checked(a, b, c, size(d), factors, stat)
        if (stat /= THOMAS_OK) return
        call solve_thomas_complex(factors, d, x, stat)
    end subroutine thomas_complex

    !> Como em thomas.py, dimensões incompatíveis do RHS são detectadas antes da fatoração.
    subroutine prepare_checked(a, b, c, n_rhs, factors, stat)
        real(dp), intent(in) :: a(:), b(:), c(:)
        integer, intent(in) :: n_rhs
        type(tridiagonal_factors), intent(out) :: factors
        integer, intent(out) :: stat

        if (size(b) >= 1 .and. n_rhs /= size(b)) then
            stat = THOMAS_ERR_DIMENSION
            return
        end if
        call prepare_thomas(a, b, c, factors, stat)
    end subroutine prepare_checked

    ! ------------------------------------------------------------------
    ! Thomas periódico (Algoritmo 12.6): M = M* + v w^T
    ! ------------------------------------------------------------------

    !> Prepara a matriz periódica: M* z = v, com v = (a_1, 0, ..., 0, c_n).
    subroutine prepare_cyclic_thomas(a, b, c, prepared, stat)
        real(dp), intent(in) :: a(:), b(:), c(:)
        type(cyclic_factors), intent(out) :: prepared
        integer, intent(out) :: stat
        real(dp) :: b_star(size(b)), v(size(b))
        real(dp), allocatable :: z(:)
        integer :: n

        n = size(b)
        if (n < 3) then
            stat = THOMAS_ERR_DIMENSION
            return
        end if
        if (size(a) /= n .or. size(c) /= n) then
            stat = THOMAS_ERR_DIMENSION
            return
        end if
        if (.not. (all(ieee_is_finite(a)) .and. all(ieee_is_finite(b)) &
                   .and. all(ieee_is_finite(c)))) then
            stat = THOMAS_ERR_NONFINITE
            return
        end if

        ! M* difere de M apenas em b_1 - a_1 e b_n - c_n; os cantos saem da matriz.
        b_star = b
        b_star(1) = b_star(1) - a(1)
        b_star(n) = b_star(n) - c(n)
        v = 0.0_dp
        v(1) = a(1)
        v(n) = c(n)

        call factor_tridiagonal(a(2:n), b_star, c(1:n - 1), prepared%factors, stat)
        if (stat /= THOMAS_OK) return
        allocate(z(n))
        call substitute(prepared%factors, v, z)
        prepared%denominator = 1.0_dp + z(1) + z(n)
        if (.not. (all(ieee_is_finite(z)) .and. ieee_is_finite(prepared%denominator))) then
            stat = THOMAS_ERR_OVERFLOW
            return
        end if
        if (abs(prepared%denominator) < DENOMINATOR_TOLERANCE) then
            stat = THOMAS_ERR_DENOMINATOR
            return
        end if
        ! z só é transferido após todas as verificações: sem z, a preparação é rejeitada.
        call move_alloc(z, prepared%z)
        stat = THOMAS_OK
    end subroutine prepare_cyclic_thomas

    !> x = y - [(y_1 + y_n)/(1 + z_1 + z_n)] z, com M* y = d.
    subroutine cyclic_correction(prepared, d, x)
        type(cyclic_factors), intent(in) :: prepared
        real(dp), intent(in) :: d(:)
        real(dp), intent(out) :: x(:)
        
        real(dp) :: factor
        integer :: n

        n = prepared%factors%n
        call substitute(prepared%factors, d, x)
        factor = (x(1) + x(n)) / prepared%denominator
        x = x - factor * prepared%z
    end subroutine cyclic_correction

    logical function cyclic_ready(prepared)
        type(cyclic_factors), intent(in) :: prepared

        cyclic_ready = prepared%factors%n >= 3 .and. allocated(prepared%z)
    end function cyclic_ready

    subroutine solve_cyclic_thomas_real(prepared, d, x, stat)
        type(cyclic_factors), intent(in) :: prepared
        real(dp), intent(in) :: d(:)
        real(dp), intent(out) :: x(:)
        integer, intent(out) :: stat

        if (.not. cyclic_ready(prepared)) then
            stat = THOMAS_ERR_DIMENSION
            return
        end if
        call check_rhs(prepared%factors%n, d, size(x), stat)
        if (stat /= THOMAS_OK) return
        call cyclic_correction(prepared, d, x)
        if (.not. all(ieee_is_finite(x))) stat = THOMAS_ERR_OVERFLOW
    end subroutine solve_cyclic_thomas_real

    subroutine solve_cyclic_thomas_complex(prepared, d, x, stat)
        type(cyclic_factors), intent(in) :: prepared
        complex(dp), intent(in) :: d(:)
        complex(dp), intent(out) :: x(:)
        integer, intent(out) :: stat
        real(dp) :: x_re(size(d)), x_im(size(d))

        if (.not. cyclic_ready(prepared)) then
            stat = THOMAS_ERR_DIMENSION
            return
        end if
        call check_rhs(prepared%factors%n, real(d, dp), size(x), stat)
        if (stat == THOMAS_OK) call check_rhs(prepared%factors%n, aimag(d), size(x), stat)
        if (stat /= THOMAS_OK) return
        call cyclic_correction(prepared, real(d, dp), x_re)
        call cyclic_correction(prepared, aimag(d), x_im)
        if (.not. (all(ieee_is_finite(x_re)) .and. all(ieee_is_finite(x_im)))) then
            stat = THOMAS_ERR_OVERFLOW
            return
        end if
        x = cmplx(x_re, x_im, kind=dp)
    end subroutine solve_cyclic_thomas_complex

    subroutine cyclic_thomas_real(a, b, c, d, x, stat)
        real(dp), intent(in) :: a(:), b(:), c(:), d(:)
        real(dp), intent(out) :: x(:)
        integer, intent(out) :: stat
        type(cyclic_factors) :: prepared

        call prepare_cyclic_checked(a, b, c, size(d), prepared, stat)
        if (stat /= THOMAS_OK) return
        call solve_cyclic_thomas_real(prepared, d, x, stat)
    end subroutine cyclic_thomas_real

    subroutine cyclic_thomas_complex(a, b, c, d, x, stat)
        real(dp), intent(in) :: a(:), b(:), c(:)
        complex(dp), intent(in) :: d(:)
        complex(dp), intent(out) :: x(:)
        integer, intent(out) :: stat
        type(cyclic_factors) :: prepared

        call prepare_cyclic_checked(a, b, c, size(d), prepared, stat)
        if (stat /= THOMAS_OK) return
        call solve_cyclic_thomas_complex(prepared, d, x, stat)
    end subroutine cyclic_thomas_complex

    subroutine prepare_cyclic_checked(a, b, c, n_rhs, prepared, stat)
        real(dp), intent(in) :: a(:), b(:), c(:)
        integer, intent(in) :: n_rhs
        type(cyclic_factors), intent(out) :: prepared
        integer, intent(out) :: stat

        if (size(b) >= 3 .and. n_rhs /= size(b)) then
            stat = THOMAS_ERR_DIMENSION
            return
        end if
        call prepare_cyclic_thomas(a, b, c, prepared, stat)
    end subroutine prepare_cyclic_checked

    !> Lote (n, m): uma coluna por lado direito, colunas contíguas na memória.
    subroutine solve_cyclic_thomas_batch_real(prepared, rhs, x, stat)
        type(cyclic_factors), intent(in) :: prepared
        real(dp), intent(in) :: rhs(:, :)
        real(dp), intent(out) :: x(:, :)
        integer, intent(out) :: stat
        integer :: j

        if (.not. cyclic_ready(prepared) .or. size(rhs, 1) /= prepared%factors%n &
            .or. size(rhs, 2) < 1 .or. any(shape(x) /= shape(rhs))) then
            stat = THOMAS_ERR_DIMENSION
            return
        end if
        if (.not. all(ieee_is_finite(rhs))) then
            stat = THOMAS_ERR_NONFINITE
            return
        end if
        do j = 1, size(rhs, 2)
            call cyclic_correction(prepared, rhs(:, j), x(:, j))
        end do
        stat = THOMAS_OK
        if (.not. all(ieee_is_finite(x))) stat = THOMAS_ERR_OVERFLOW
    end subroutine solve_cyclic_thomas_batch_real

    subroutine solve_cyclic_thomas_batch_complex(prepared, rhs, x, stat)
        type(cyclic_factors), intent(in) :: prepared
        complex(dp), intent(in) :: rhs(:, :)
        complex(dp), intent(out) :: x(:, :)
        integer, intent(out) :: stat
        real(dp) :: x_re(size(rhs, 1)), x_im(size(rhs, 1))
        integer :: j

        if (.not. cyclic_ready(prepared) .or. size(rhs, 1) /= prepared%factors%n &
            .or. size(rhs, 2) < 1 .or. any(shape(x) /= shape(rhs))) then
            stat = THOMAS_ERR_DIMENSION
            return
        end if
        if (.not. (all(ieee_is_finite(real(rhs, dp))) .and. all(ieee_is_finite(aimag(rhs))))) then
            stat = THOMAS_ERR_NONFINITE
            return
        end if
        stat = THOMAS_OK
        do j = 1, size(rhs, 2)
            call cyclic_correction(prepared, real(rhs(:, j), dp), x_re)
            call cyclic_correction(prepared, aimag(rhs(:, j)), x_im)
            if (.not. (all(ieee_is_finite(x_re)) .and. all(ieee_is_finite(x_im)))) then
                stat = THOMAS_ERR_OVERFLOW
                return
            end if
            x(:, j) = cmplx(x_re, x_im, kind=dp)
        end do
    end subroutine solve_cyclic_thomas_batch_complex

end module linear_solvers_mod
