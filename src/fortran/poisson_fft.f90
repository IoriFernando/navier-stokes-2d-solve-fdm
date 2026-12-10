! Poisson periódico por FFT bidimensional (microetapa 10.8).
!
! Tradução de src/python/poisson_fft.py. Resolve L_h phi = rhs na malha
! periódica (nx, ny), com phi de média nula (Danaila et al., 2006, cap. 12,
! eqs. 12.44-12.49). Os modos de Fourier diagonalizam o Laplaciano de cinco
! pontos, com autovalores
!   lambda(k, l) = -(2 sin(pi f_k) / dx)^2 - (2 sin(pi f_l) / dy)^2,
! f = numpy.fft.fftfreq(n) = [0, 1, ..., -1] * (1/n). O modo (0, 0) é nulo e
! exige RHS de média nula (compatibilidade, verificada com 64 eps relativo).
!
! A FFT 1D vem do fftpack (fortran-lang, src/fortran/third_party/fftpack):
! zfftf é a transformada direta não normalizada e zfftb a inversa não
! normalizada. A FFT2 aplica a FFT 1D ao longo de y e depois de x; a inversa
! divide por ny e nx, como numpy.fft.ifft2 (norm="backward").
module poisson_fft_mod
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    use reductions_mod, only: numpy_mean
    implicit none
    private

    !> Códigos de stat (correspondem aos erros de poisson_fft.py).
    integer, parameter, public :: POISSON_OK = 0
    integer, parameter, public :: POISSON_ERR_DIMENSION = 1     ! Nx, Ny < 3 ou forma errada
    integer, parameter, public :: POISSON_ERR_SPACING = 2       ! dx, dy não positivos ou não finitos
    integer, parameter, public :: POISSON_ERR_EIGENVALUES = 3   ! autovalores fora da faixa
    integer, parameter, public :: POISSON_ERR_NONFINITE = 4     ! RHS não finito
    integer, parameter, public :: POISSON_ERR_INCOMPATIBLE = 5  ! média do RHS acima de 64 eps
    integer, parameter, public :: POISSON_ERR_OVERFLOW = 6      ! FFT ou IFFT não finitas
    integer, parameter, public :: POISSON_ERR_IMAGINARY = 7     ! parte imaginária residual

    !> Equivalente a PreparedPoissonFFT, com as tabelas do fftpack de cada direção.
    type, public :: poisson_fft_type
        integer :: nx = 0, ny = 0
        real(dp) :: dx = 0.0_dp, dy = 0.0_dp
        real(dp), allocatable :: eigenvalues(:, :)
        real(dp), allocatable :: wsave_x(:), wsave_y(:)
    end type poisson_fft_type

    public :: prepare_poisson_fft, solve_poisson_fft, fft2, ifft2

    !> Interfaces explícitas das rotinas externas do fftpack (c: 2n reais intercalados).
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

contains

    !> Autovalores da segunda diferença central periódica de uma direção.
    !! overflow indica que 2 sin(pi f)/h ou seu quadrado excederiam a faixa
    !! (FloatingPointError no Python); o teste precede a operação.
    subroutine direction_eigenvalues(n, spacing, eig, overflow)
        integer, intent(in) :: n
        real(dp), intent(in) :: spacing
        real(dp), intent(out) :: eig(n)
        logical, intent(out) :: overflow
        real(dp), parameter :: PI = acos(-1.0_dp)
        real(dp) :: frequency, factor, numerator
        integer :: k, index

        ! fftfreq: inteiros [0..(n-1)/2, -(n/2)..-1] multiplicados por 1/n.
        do k = 1, n
            index = k - 1
            if (index > (n - 1) / 2) index = index - n
            frequency = real(index, dp) * (1.0_dp / real(n, dp))
            ! cos(2t) - 1 = -2 sin(t)**2.
            numerator = 2.0_dp * sin(PI * frequency)
            overflow = abs(numerator) / huge(1.0_dp) > spacing
            if (overflow) return
            factor = numerator / spacing
            overflow = abs(factor) > sqrt(huge(1.0_dp))
            if (overflow) return
            eig(k) = -(factor * factor)
        end do
    end subroutine direction_eigenvalues

    !> Prepara os autovalores e as tabelas da FFT para a malha (nx, ny).
    subroutine prepare_poisson_fft(nx, ny, dx, dy, prepared, stat)
        integer, intent(in) :: nx, ny
        real(dp), intent(in) :: dx, dy
        type(poisson_fft_type), intent(out) :: prepared
        integer, intent(out) :: stat
        real(dp), allocatable :: kx(:), ky(:)
        logical :: overflow_x, overflow_y
        integer :: i, j

        if (nx < 3 .or. ny < 3) then
            stat = POISSON_ERR_DIMENSION
            return
        end if
        stat = POISSON_ERR_SPACING
        if (.not. (ieee_is_finite(dx) .and. ieee_is_finite(dy))) return
        if (.not. (dx > 0.0_dp .and. dy > 0.0_dp)) return
        stat = POISSON_ERR_EIGENVALUES
        allocate(kx(nx), ky(ny))
        call direction_eigenvalues(nx, dx, kx, overflow_x)
        call direction_eigenvalues(ny, dy, ky, overflow_y)
        if (overflow_x .or. overflow_y) return
        ! Autovalores nulos fora do modo 0 tornariam o sistema singular.
        if (.not. (all(kx(2:) < 0.0_dp) .and. all(ky(2:) < 0.0_dp))) return
        ! A soma de dois negativos estoura se |kx| > huge - |ky|.
        if (maxval(abs(kx)) > huge(1.0_dp) - maxval(abs(ky))) return
        allocate(prepared%eigenvalues(nx, ny))
        do j = 1, ny
            do i = 1, nx
                prepared%eigenvalues(i, j) = kx(i) + ky(j)
            end do
        end do
        prepared%eigenvalues(1, 1) = 0.0_dp

        allocate(prepared%wsave_x(4 * nx + 15), prepared%wsave_y(4 * ny + 15))
        call zffti(nx, prepared%wsave_x)
        call zffti(ny, prepared%wsave_y)
        prepared%dx = dx
        prepared%dy = dy
        prepared%nx = nx
        prepared%ny = ny
        stat = POISSON_OK
    end subroutine prepare_poisson_fft

    !> FFT 1D direta (sign = -1) ou inversa não normalizada (sign = +1) de cada
    !! linha (direção 1) ou coluna (direção 2) de (re, im).
    subroutine transform(re, im, direction, inverse, wsave)
        real(dp), intent(inout) :: re(:, :), im(:, :)
        integer, intent(in) :: direction
        logical, intent(in) :: inverse
        real(dp), intent(in) :: wsave(:)
        real(dp), allocatable :: c(:), work(:)
        integer :: n, m, line

        n = size(re, direction)
        m = size(re, 3 - direction)
        allocate(c(2 * n), work(size(wsave)))
        ! O fftpack declara wsave intent(inout); a cópia mantém a preparação imutável.
        work = wsave
        do line = 1, m
            if (direction == 1) then
                c(1::2) = re(:, line)
                c(2::2) = im(:, line)
            else
                c(1::2) = re(line, :)
                c(2::2) = im(line, :)
            end if
            if (inverse) then
                call zfftb(n, c, work)
            else
                call zfftf(n, c, work)
            end if
            if (direction == 1) then
                re(:, line) = c(1::2)
                im(:, line) = c(2::2)
            else
                re(line, :) = c(1::2)
                im(line, :) = c(2::2)
            end if
        end do
    end subroutine transform

    !> Equivalente a numpy.fft.fft2: FFT ao longo de y (eixo 1) e depois de x (eixo 0).
    subroutine fft2(re, im, prepared)
        real(dp), intent(inout) :: re(:, :), im(:, :)
        type(poisson_fft_type), intent(in) :: prepared

        call transform(re, im, 2, .false., prepared%wsave_y)
        call transform(re, im, 1, .false., prepared%wsave_x)
    end subroutine fft2

    !> Equivalente a numpy.fft.ifft2: cada direção é dividida por n (multiplicação
    !! por 1/n, como o fator fct do pocketfft).
    subroutine ifft2(re, im, prepared)
        real(dp), intent(inout) :: re(:, :), im(:, :)
        type(poisson_fft_type), intent(in) :: prepared
        real(dp) :: factor

        call transform(re, im, 2, .true., prepared%wsave_y)
        factor = 1.0_dp / real(prepared%ny, dp)
        re = re * factor
        im = im * factor
        call transform(re, im, 1, .true., prepared%wsave_x)
        factor = 1.0_dp / real(prepared%nx, dp)
        re = re * factor
        im = im * factor
    end subroutine ifft2

    !> Resolve L_h phi = rhs com média nula. A preparação deve ser da mesma malha.
    subroutine solve_poisson_fft(rhs, prepared, phi, stat)
        real(dp), intent(in) :: rhs(:, :)
        type(poisson_fft_type), intent(in) :: prepared
        real(dp), intent(out) :: phi(:, :)
        integer, intent(out) :: stat
        real(dp), parameter :: ROUNDOFF = 64 * epsilon(1.0_dp)
        real(dp), allocatable :: re(:, :), im(:, :)
        real(dp) :: scale, mean_scaled, phi_scale
        integer :: i, j

        if (prepared%nx < 3 .or. size(rhs, 1) /= prepared%nx .or. size(rhs, 2) /= prepared%ny &
            .or. any(shape(phi) /= shape(rhs))) then
            stat = POISSON_ERR_DIMENSION
            return
        end if
        if (.not. all(ieee_is_finite(rhs))) then
            stat = POISSON_ERR_NONFINITE
            return
        end if

        ! Compatibilidade: |mean(rhs / max|rhs|)| <= 64 eps, com a soma do NumPy.
        scale = maxval(abs(rhs))
        mean_scaled = 0.0_dp
        if (scale > 0.0_dp) mean_scaled = numpy_mean(rhs / scale)
        if (abs(mean_scaled) > ROUNDOFF) then
            stat = POISSON_ERR_INCOMPATIBLE
            return
        end if

        re = rhs
        allocate(im(prepared%nx, prepared%ny))
        im = 0.0_dp
        call fft2(re, im, prepared)
        if (.not. (all(ieee_is_finite(re)) .and. all(ieee_is_finite(im)))) then
            stat = POISSON_ERR_OVERFLOW
            return
        end if
        ! O modo (0, 0) é zerado; os demais dividem partes real e imaginária
        ! separadamente (o recíproco de um divisor subnormal estouraria).
        re(1, 1) = 0.0_dp
        im(1, 1) = 0.0_dp
        do j = 1, prepared%ny
            do i = 1, prepared%nx
                if (i == 1 .and. j == 1) cycle
                re(i, j) = re(i, j) / prepared%eigenvalues(i, j)
                im(i, j) = im(i, j) / prepared%eigenvalues(i, j)
            end do
        end do
        call ifft2(re, im, prepared)
        if (.not. (all(ieee_is_finite(re)) .and. all(ieee_is_finite(im)))) then
            stat = POISSON_ERR_OVERFLOW
            return
        end if
        phi_scale = maxval(abs(re))
        if (maxval(abs(im)) > ROUNDOFF * phi_scale) then
            stat = POISSON_ERR_IMAGINARY
            return
        end if
        phi = re
        stat = POISSON_OK
    end subroutine solve_poisson_fft

end module poisson_fft_mod
