! Somas de redução com a mesma ordem de arredondamento do NumPy (microetapa 10.8).
!
! np.sum e np.mean de float64 usam soma pairwise (numpy/_core/src/umath/
! loops_utils.h.src, pairwise_sum): blocos de até 128 elementos somados com
! oito acumuladores, divisão recursiva acima disso, e acumulação sequencial
! dos blocos de 8192 elementos do buffer de redução. Um array (nx, ny) é
! percorrido na ordem C do Python (o índice j, de y, varia mais rápido).
! A soma sequencial do Fortran (sum) difere no último bit; a média de p e a
! compatibilidade do RHS do Poisson entram na trajetória, por isso a ordem do
! NumPy é reproduzida. A equivalência foi verificada bit a bit (registro 10.8).
module reductions_mod
    use precision_mod, only: dp
    implicit none
    private

    !> Tamanho do bloco pairwise (PW_BLOCKSIZE) e do buffer de redução do NumPy.
    integer, parameter :: PW_BLOCKSIZE = 128
    integer, parameter :: BUFFER_SIZE = 8192

    public :: numpy_sum, numpy_mean

contains

    !> np.sum(field) para field de forma (nx, ny) em ordem C.
    real(dp) function numpy_sum(field)
        real(dp), intent(in) :: field(:, :)
        real(dp), allocatable :: flat(:)
        integer :: n, start

        ! Ordem C: flat(k) = field(i, j), k = (i-1)*ny + j.
        flat = reshape(transpose(field), [size(field)])
        n = size(flat)
        numpy_sum = 0.0_dp
        do start = 1, n, BUFFER_SIZE
            numpy_sum = numpy_sum + pairwise_sum(flat(start:min(n, start + BUFFER_SIZE - 1)))
        end do
    end function numpy_sum

    !> np.mean(field) = np.sum(field) / n.
    real(dp) function numpy_mean(field)
        real(dp), intent(in) :: field(:, :)

        numpy_mean = numpy_sum(field) / real(size(field), dp)
    end function numpy_mean

    recursive real(dp) function pairwise_sum(a) result(res)
        real(dp), intent(in) :: a(:)
        real(dp) :: r(8)
        integer :: n, n2, i

        n = size(a)
        if (n < 8) then
            res = -0.0_dp
            do i = 1, n
                res = res + a(i)
            end do
        else if (n <= PW_BLOCKSIZE) then
            r = a(1:8)
            i = 9
            do while (i <= n - modulo(n, 8))
                r = r + a(i:i + 7)
                i = i + 8
            end do
            res = ((r(1) + r(2)) + (r(3) + r(4))) + ((r(5) + r(6)) + (r(7) + r(8)))
            do while (i <= n)
                res = res + a(i)
                i = i + 1
            end do
        else
            n2 = n / 2
            n2 = n2 - modulo(n2, 8)
            res = pairwise_sum(a(1:n2)) + pairwise_sum(a(n2 + 1:n))
        end if
    end function pairwise_sum

end module reductions_mod
