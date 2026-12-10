! Extrapolação explícita de Adams-Bashforth para passo constante (microetapa 10.10).
!
! Tradução de src/python/time_integration.py (Danaila et al., 2006, cap. 12,
! eq. 12.9): H_AB2 = 3/2 H^n - 1/2 H^(n-1), escrito como
!   atual + (0.5 atual - 0.5 anterior),
! forma que escala antes da diferença e evita estouro intermediário. Sem
! histórico (argumento ausente, None no Python), retorna uma cópia de H^n:
! partida por Euler. O chamador mantém o histórico e aplica dt.
module time_integration_mod
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    implicit none
    private

    !> Códigos de stat (correspondem aos ValueError de time_integration.py).
    integer, parameter, public :: AB2_OK = 0
    integer, parameter, public :: AB2_ERR_DIMENSION = 1   ! formas diferentes
    integer, parameter, public :: AB2_ERR_NONFINITE = 2   ! campo não finito
    integer, parameter, public :: AB2_ERR_OVERFLOW = 3    ! resultado não finito

    public :: adams_bashforth

contains

    !> Contribuição AB2 em result; h_anterior opcional (partida por Euler).
    subroutine adams_bashforth(h_atual, result, stat, h_anterior)
        real(dp), intent(in) :: h_atual(:, :)
        real(dp), intent(out) :: result(:, :)
        integer, intent(out) :: stat
        real(dp), intent(in), optional :: h_anterior(:, :)

        if (any(shape(result) /= shape(h_atual))) then
            stat = AB2_ERR_DIMENSION
            return
        end if
        if (.not. all(ieee_is_finite(h_atual))) then
            stat = AB2_ERR_NONFINITE
            return
        end if
        if (.not. present(h_anterior)) then
            result = h_atual
            stat = AB2_OK
            return
        end if
        if (.not. all(ieee_is_finite(h_anterior))) then
            stat = AB2_ERR_NONFINITE
            return
        end if
        if (any(shape(h_anterior) /= shape(h_atual))) then
            stat = AB2_ERR_DIMENSION
            return
        end if
        result = h_atual + (0.5_dp * h_atual - 0.5_dp * h_anterior)
        stat = AB2_OK
        if (.not. all(ieee_is_finite(result))) stat = AB2_ERR_OVERFLOW
    end subroutine adams_bashforth

end module time_integration_mod
