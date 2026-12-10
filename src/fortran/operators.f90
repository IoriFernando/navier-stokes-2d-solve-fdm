! Operadores de diferenças finitas na malha escalonada periódica (microetapa 10.5).
!
! Tradução de src/python/operators.py. Campos de forma (nx, ny), x na primeira
! dimensão. Os vizinhos periódicos vêm das tabelas ip/im de grid_mod, que
! reproduzem np.roll: f(ip(i), j) = np.roll(f, -1, axis=0)[i-1, j-1] em base 0.
! Fórmulas (Danaila et al., 2006, cap. 12, eqs. 12.20-12.27):
!   derivative_x  = (f(i+1,j) - f(i-1,j)) / (2 dx)          na posição de f
!   laplacian     = (f(i+1)-2f+f(i-1))/dx/dx + (idem em y)  na posição de f
!   pressure_gradient: G_h p = ((p(i)-p(i-1))/dx, (p(j)-p(j-1))/dy) em u e v
!   divergence:   D_h(u,v) = (u(i+1)-u(i))/dx + (v(j+1)-v(j))/dy no centro
!   vorticity:    (v(i)-v(i-1))/dx - (u(j)-u(j-1))/dy       no vértice
! A ordem das operações é a do Python (por exemplo, /dx/dx no Laplaciano), o
! que torna o resultado idêntico bit a bit para a mesma entrada.
module operators_mod
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    use grid_mod, only: grid_type
    implicit none
    private

    !> Códigos de stat (correspondem aos erros de operators.py).
    integer, parameter, public :: OPERATORS_OK = 0
    integer, parameter, public :: OPERATORS_ERR_DIMENSION = 1  ! forma diferente de (nx, ny)
    integer, parameter, public :: OPERATORS_ERR_NONFINITE = 2  ! campo com NaN ou infinito
    integer, parameter, public :: OPERATORS_ERR_OVERFLOW = 3   ! resultado não finito

    public :: derivative_x, derivative_y, laplacian, pressure_gradient
    public :: divergence, vorticity, check_scalar_field

contains

    !> Equivalente a _scalar_field: forma (nx, ny) da malha e valores finitos.
    subroutine check_scalar_field(field, grid, stat)
        real(dp), intent(in) :: field(:, :)
        type(grid_type), intent(in) :: grid
        integer, intent(out) :: stat

        stat = OPERATORS_OK
        if (grid%nx < 3 .or. size(field, 1) /= grid%nx .or. size(field, 2) /= grid%ny) then
            stat = OPERATORS_ERR_DIMENSION
        else if (.not. all(ieee_is_finite(field))) then
            stat = OPERATORS_ERR_NONFINITE
        end if
    end subroutine check_scalar_field

    !> Verifica a forma da saída e a finitude do resultado.
    subroutine check_output(result, grid, stat)
        real(dp), intent(in) :: result(:, :)
        type(grid_type), intent(in) :: grid
        integer, intent(out) :: stat

        stat = OPERATORS_OK
        if (.not. all(ieee_is_finite(result))) stat = OPERATORS_ERR_OVERFLOW
        if (size(result, 1) /= grid%nx .or. size(result, 2) /= grid%ny) &
            stat = OPERATORS_ERR_DIMENSION
    end subroutine check_output

    !> (f[i+1,j] - f[i-1,j]) / (2*dx) na posição de f.
    subroutine derivative_x(field, grid, result, stat)
        real(dp), intent(in) :: field(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(out) :: result(:, :)
        integer, intent(out) :: stat
        integer :: i, j

        call check_scalar_field(field, grid, stat)
        if (stat == OPERATORS_OK) call check_shape(result, grid, stat)
        if (stat /= OPERATORS_OK) return
        do j = 1, grid%ny
            do i = 1, grid%nx
                result(i, j) = (field(grid%ip_x(i), j) - field(grid%im_x(i), j)) &
                               / (2 * grid%dx)
            end do
        end do
        call check_output(result, grid, stat)
    end subroutine derivative_x

    !> (f[i,j+1] - f[i,j-1]) / (2*dy) na posição de f.
    subroutine derivative_y(field, grid, result, stat)
        real(dp), intent(in) :: field(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(out) :: result(:, :)
        integer, intent(out) :: stat
        integer :: i, j

        call check_scalar_field(field, grid, stat)
        if (stat == OPERATORS_OK) call check_shape(result, grid, stat)
        if (stat /= OPERATORS_OK) return
        do j = 1, grid%ny
            do i = 1, grid%nx
                result(i, j) = (field(i, grid%ip_y(j)) - field(i, grid%im_y(j))) &
                               / (2 * grid%dy)
            end do
        end do
        call check_output(result, grid, stat)
    end subroutine derivative_y

    !> Estêncil periódico de cinco pontos. Dividir duas vezes por dx evita
    !! formar dx**2 fora da faixa de float64, como em operators.py.
    subroutine laplacian(field, grid, result, stat)
        real(dp), intent(in) :: field(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(out) :: result(:, :)
        integer, intent(out) :: stat
        real(dp) :: second_x, second_y
        integer :: i, j

        call check_scalar_field(field, grid, stat)
        if (stat == OPERATORS_OK) call check_shape(result, grid, stat)
        if (stat /= OPERATORS_OK) return
        do j = 1, grid%ny
            do i = 1, grid%nx
                second_x = (field(grid%ip_x(i), j) - 2 * field(i, j) + field(grid%im_x(i), j)) &
                           / grid%dx / grid%dx
                second_y = (field(i, grid%ip_y(j)) - 2 * field(i, j) + field(i, grid%im_y(j))) &
                           / grid%dy / grid%dy
                result(i, j) = second_x + second_y
            end do
        end do
        call check_output(result, grid, stat)
    end subroutine laplacian

    !> Gradiente de p (centros) nas faces de u (gradient_x) e de v (gradient_y).
    subroutine pressure_gradient(p, grid, gradient_x, gradient_y, stat)
        real(dp), intent(in) :: p(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(out) :: gradient_x(:, :), gradient_y(:, :)
        integer, intent(out) :: stat
        integer :: i, j

        call check_scalar_field(p, grid, stat)
        if (stat == OPERATORS_OK) call check_shape(gradient_x, grid, stat)
        if (stat == OPERATORS_OK) call check_shape(gradient_y, grid, stat)
        if (stat /= OPERATORS_OK) return
        ! A face i fica entre os centros i-1 e i; o mesmo vale em y.
        do j = 1, grid%ny
            do i = 1, grid%nx
                gradient_x(i, j) = (p(i, j) - p(grid%im_x(i), j)) / grid%dx
                gradient_y(i, j) = (p(i, j) - p(i, grid%im_y(j))) / grid%dy
            end do
        end do
        call check_output(gradient_x, grid, stat)
        if (stat == OPERATORS_OK) call check_output(gradient_y, grid, stat)
    end subroutine pressure_gradient

    !> Divergência no centro a partir das velocidades nas faces.
    subroutine divergence(u, v, grid, result, stat)
        real(dp), intent(in) :: u(:, :), v(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(out) :: result(:, :)
        integer, intent(out) :: stat
        integer :: i, j

        call check_scalar_field(u, grid, stat)
        if (stat == OPERATORS_OK) call check_scalar_field(v, grid, stat)
        if (stat == OPERATORS_OK) call check_shape(result, grid, stat)
        if (stat /= OPERATORS_OK) return
        ! As faces i e i+1 delimitam o centro na direção x.
        do j = 1, grid%ny
            do i = 1, grid%nx
                result(i, j) = (u(grid%ip_x(i), j) - u(i, j)) / grid%dx &
                               + (v(i, grid%ip_y(j)) - v(i, j)) / grid%dy
            end do
        end do
        call check_output(result, grid, stat)
    end subroutine divergence

    !> Vorticidade escalar nos vértices: dv/dx - du/dy.
    subroutine vorticity(u, v, grid, result, stat)
        real(dp), intent(in) :: u(:, :), v(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(out) :: result(:, :)
        integer, intent(out) :: stat
        integer :: i, j

        call check_scalar_field(u, grid, stat)
        if (stat == OPERATORS_OK) call check_scalar_field(v, grid, stat)
        if (stat == OPERATORS_OK) call check_shape(result, grid, stat)
        if (stat /= OPERATORS_OK) return
        do j = 1, grid%ny
            do i = 1, grid%nx
                result(i, j) = (v(i, j) - v(grid%im_x(i), j)) / grid%dx &
                               - (u(i, j) - u(i, grid%im_y(j))) / grid%dy
            end do
        end do
        call check_output(result, grid, stat)
    end subroutine vorticity

    subroutine check_shape(result, grid, stat)
        real(dp), intent(in) :: result(:, :)
        type(grid_type), intent(in) :: grid
        integer, intent(out) :: stat

        stat = OPERATORS_OK
        if (size(result, 1) /= grid%nx .or. size(result, 2) /= grid%ny) &
            stat = OPERATORS_ERR_DIMENSION
    end subroutine check_shape

end module operators_mod
