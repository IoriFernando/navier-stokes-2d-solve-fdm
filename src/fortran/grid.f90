! Malha cartesiana uniforme e índices periódicos (microetapa 10.4).
!
! Tradução de src/python/grid.py. O domínio [0, Lx) x [0, Ly) é periódico e
! cada campo p, u, v, omega tem forma (nx, ny), com x na primeira dimensão,
! como o eixo 0 do Python. O ponto Python [i, j] corresponde ao ponto Fortran
! (i+1, j+1) na mesma posição física (Danaila et al., 2006, cap. 12, Fig. 12.2):
!   - p e chi nos centros  ((i-1/2) dx, (j-1/2) dy)  -> x_secondary, y_secondary;
!   - u nas faces oeste    ((i-1) dx,   (j-1/2) dy)  -> x_primary,   y_secondary;
!   - v nas faces sul      ((i-1/2) dx, (j-1) dy)    -> x_secondary, y_primary;
!   - omega nos vértices   ((i-1) dx,   (j-1) dy)    -> x_primary,   y_primary.
! As tabelas ip/im substituem np.roll: ip_x(i) é o vizinho i+1 e im_x(i) o
! vizinho i-1, com retorno periódico à outra borda (idem em y).
module grid_mod
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    implicit none
    private

    !> Códigos de stat (correspondem aos ValueError de grid.py).
    integer, parameter, public :: GRID_OK = 0
    integer, parameter, public :: GRID_ERR_DIMENSION = 1   ! Nx, Ny ou período < 3
    integer, parameter, public :: GRID_ERR_DOMAIN = 2      ! Lx, Ly não positivos ou não finitos
    integer, parameter, public :: GRID_ERR_SPACING = 3     ! dx ou dy nulo em precisão dupla

    !> Equivalente ao dicionário de create_grid; n = 0 indica malha não criada.
    type, public :: grid_type
        real(dp) :: lx = 0.0_dp, ly = 0.0_dp
        integer :: nx = 0, ny = 0
        real(dp) :: dx = 0.0_dp, dy = 0.0_dp
        real(dp), allocatable :: x_primary(:), y_primary(:)
        real(dp), allocatable :: x_secondary(:), y_secondary(:)
        integer, allocatable :: ip_x(:), im_x(:), ip_y(:), im_y(:)
    end type grid_type

    public :: create_grid, periodic_index

contains

    !> Cria coordenadas 1D escalonadas e tabelas de vizinhos periódicos.
    subroutine create_grid(lx, ly, nx, ny, grid, stat)
        real(dp), intent(in) :: lx, ly
        integer, intent(in) :: nx, ny
        type(grid_type), intent(out) :: grid
        integer, intent(out) :: stat
        real(dp) :: dx, dy
        integer :: i

        ! A comparação ordenada com NaN sinaliza invalid: testar a finitude antes.
        if (.not. (ieee_is_finite(lx) .and. ieee_is_finite(ly))) then
            stat = GRID_ERR_DOMAIN
            return
        end if
        if (lx <= 0.0_dp .or. ly <= 0.0_dp) then
            stat = GRID_ERR_DOMAIN
            return
        end if
        if (nx < 3 .or. ny < 3) then
            stat = GRID_ERR_DIMENSION
            return
        end if
        dx = lx / real(nx, dp)
        dy = ly / real(ny, dp)
        ! Quocientes de positivos finitos: não positivo significa arredondado a zero.
        if (.not. (dx > 0.0_dp .and. dy > 0.0_dp)) then
            stat = GRID_ERR_SPACING
            return
        end if

        grid%lx = lx
        grid%ly = ly
        grid%dx = dx
        grid%dy = dy
        ! Mesma expressão de np.arange(n) * dx e (np.arange(n) + 0.5) * dx.
        grid%x_primary = [(real(i - 1, dp) * dx, i = 1, nx)]
        grid%y_primary = [(real(i - 1, dp) * dy, i = 1, ny)]
        grid%x_secondary = [((real(i - 1, dp) + 0.5_dp) * dx, i = 1, nx)]
        grid%y_secondary = [((real(i - 1, dp) + 0.5_dp) * dy, i = 1, ny)]
        grid%ip_x = [(modulo(i, nx) + 1, i = 1, nx)]
        grid%im_x = [(modulo(i - 2, nx) + 1, i = 1, nx)]
        grid%ip_y = [(modulo(i, ny) + 1, i = 1, ny)]
        grid%im_y = [(modulo(i - 2, ny) + 1, i = 1, ny)]
        ! nx e ny só são definidos no sucesso: uma malha com n = 0 é inválida.
        grid%nx = nx
        grid%ny = ny
        stat = GRID_OK
    end subroutine create_grid

    !> Índice equivalente de base 1 no período de n posições: modulo(i-1, n) + 1.
    !! Corresponde a index % n do Python para o índice Python index = i - 1.
    subroutine periodic_index(index, n, result, stat)
        integer, intent(in) :: index, n
        integer, intent(out) :: result
        integer, intent(out) :: stat

        result = 0
        if (n < 3) then
            stat = GRID_ERR_DIMENSION
            return
        end if
        result = modulo(index - 1, n) + 1
        stat = GRID_OK
    end subroutine periodic_index

end module grid_mod
