! Tipos numéricos da implementação Fortran (microetapa 10.2).
!
! real(dp) e complex(dp) correspondem a numpy.float64 e numpy.complex128,
! usados pela referência em src/python. Os kinds vêm de iso_fortran_env, sem
! valores fixados manualmente e sem flags que alterem a precisão padrão.
! O sufixo _mod evita conflito com a função intrínseca precision().
module precision_mod
    use, intrinsic :: iso_fortran_env, only: real64, int32, int64
    implicit none
    private

    !> Precisão dupla IEEE 754 binary64: constantes escritas como 1.0_dp.
    integer, parameter, public :: dp = real64

    !> Inteiros de 32 e 64 bits, reexportados de iso_fortran_env.
    public :: int32, int64
end module precision_mod
