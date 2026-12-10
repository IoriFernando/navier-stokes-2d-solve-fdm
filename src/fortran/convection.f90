! Termos convectivos conservativos na malha escalonada periódica (microetapa 10.10).
!
! Tradução de src/python/convection.py (Danaila et al., 2006, cap. 12, eqs.
! 12.31 e 12.32). Fluxos normais nos centros e fluxo misto no vértice sudoeste:
!   fxx = (0.5 (u(i) + u(i+1)))^2,  fyy = (0.5 (v(j) + v(j+1)))^2,
!   fxy = 0.5 (u(j) + u(j-1)) * 0.5 (v(i) + v(i-1)),
!   Hu = -[(fxx(i) - fxx(i-1))/dx + (fxy(j+1) - fxy(j))/dy]   na face oeste,
!   Hv = -[(fxy(i+1) - fxy(i))/dx + (fyy(j) - fyy(j-1))/dy]   na face sul.
module convection_mod
    use, intrinsic :: ieee_arithmetic, only: ieee_is_finite
    use precision_mod, only: dp
    use grid_mod, only: grid_type
    use operators_mod, only: check_scalar_field, OPERATORS_OK, OPERATORS_ERR_NONFINITE
    implicit none
    private

    !> Códigos de stat (correspondem aos erros de convection.py).
    integer, parameter, public :: CONVECTION_OK = 0
    integer, parameter, public :: CONVECTION_ERR_DIMENSION = 1  ! forma ou malha inválidas
    integer, parameter, public :: CONVECTION_ERR_NONFINITE = 2  ! campo não finito
    integer, parameter, public :: CONVECTION_ERR_SPACING = 3    ! dx, dy não positivos
    integer, parameter, public :: CONVECTION_ERR_OVERFLOW = 4   ! resultado não finito

    public :: convective_terms

contains

    !> Retorna (hu, hv) nas faces oeste e sul, sem alterar u ou v.
    subroutine convective_terms(u, v, grid, hu, hv, stat)
        real(dp), intent(in) :: u(:, :), v(:, :)
        type(grid_type), intent(in) :: grid
        real(dp), intent(out) :: hu(:, :), hv(:, :)
        integer, intent(out) :: stat
        real(dp), allocatable :: fxx(:, :), fyy(:, :), fxy(:, :)
        real(dp) :: u_vertex, v_vertex
        integer :: i, j, stat_field

        if (grid%nx < 3 .or. grid%ny < 3) then
            stat = CONVECTION_ERR_DIMENSION
            return
        end if
        if (.not. (ieee_is_finite(grid%dx) .and. ieee_is_finite(grid%dy))) then
            stat = CONVECTION_ERR_SPACING
            return
        end if
        if (.not. (grid%dx > 0.0_dp .and. grid%dy > 0.0_dp)) then
            stat = CONVECTION_ERR_SPACING
            return
        end if
        call check_scalar_field(u, grid, stat_field)
        if (stat_field == OPERATORS_OK) call check_scalar_field(v, grid, stat_field)
        if (stat_field /= OPERATORS_OK) then
            stat = CONVECTION_ERR_DIMENSION
            if (stat_field == OPERATORS_ERR_NONFINITE) stat = CONVECTION_ERR_NONFINITE
            return
        end if
        if (any(shape(hu) /= shape(u)) .or. any(shape(hv) /= shape(u))) then
            stat = CONVECTION_ERR_DIMENSION
            return
        end if

        allocate(fxx(grid%nx, grid%ny), fyy(grid%nx, grid%ny), fxy(grid%nx, grid%ny))
        do j = 1, grid%ny
            do i = 1, grid%nx
                fxx(i, j) = (0.5_dp * (u(i, j) + u(grid%ip_x(i), j)))**2
                fyy(i, j) = (0.5_dp * (v(i, j) + v(i, grid%ip_y(j))))**2
                u_vertex = 0.5_dp * (u(i, j) + u(i, grid%im_y(j)))
                v_vertex = 0.5_dp * (v(i, j) + v(grid%im_x(i), j))
                fxy(i, j) = u_vertex * v_vertex
            end do
        end do
        do j = 1, grid%ny
            do i = 1, grid%nx
                hu(i, j) = -((fxx(i, j) - fxx(grid%im_x(i), j)) / grid%dx &
                             + (fxy(i, grid%ip_y(j)) - fxy(i, j)) / grid%dy)
                hv(i, j) = -((fxy(grid%ip_x(i), j) - fxy(i, j)) / grid%dx &
                             + (fyy(i, j) - fyy(i, grid%im_y(j))) / grid%dy)
            end do
        end do
        stat = CONVECTION_OK
        if (.not. (all(ieee_is_finite(hu)) .and. all(ieee_is_finite(hv)))) &
            stat = CONVECTION_ERR_OVERFLOW
    end subroutine convective_terms

end module convection_mod
