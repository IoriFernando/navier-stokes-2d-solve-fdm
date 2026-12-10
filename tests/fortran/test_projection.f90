! Testes nativos da projeção (microetapa 10.9).
!
! Reproduz os casos de experiments/projection/validation.py (tolerâncias
! RTOL = 1e-10 e ATOL = 1e-12): campo constante, campo solenoidal (phi nulo),
! gradiente puro somado a um campo solenoidal (u = u_sol + dt G phi) com a
! pressão p + phi - dt/(2 Re) L_h phi, nos dois ramos do fator da pressão.
program test_projection
    use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan
    use precision_mod, only: dp
    use grid_mod
    use operators_mod, only: divergence, laplacian, pressure_gradient
    use poisson_fft_mod
    use projection_mod
    implicit none

    real(dp), parameter :: PI = acos(-1.0_dp)
    real(dp), parameter :: RTOL = 1.0e-10_dp, ATOL = 1.0e-12_dp
    integer :: failures

    failures = 0
    call test_campo_constante()
    call test_campo_solenoidal_e_misto(2.3_dp, 1.7_dp, 11, 9, 0.1_dp, 1.0_dp, 'M03 re = 1')
    call test_campo_solenoidal_e_misto(2.0_dp, 1.0_dp, 32, 16, 0.001_dp, 1000.0_dp, 'M02 re = 1000')
    call test_campo_solenoidal_e_misto(1.0_dp, 1.0_dp, 64, 64, 0.01_dp, 100.0_dp, 'M06 re = 100')
    call test_campo_solenoidal_e_misto(1.0_dp, 8.0_dp, 8, 64, 0.001_dp, 0.5_dp, 'M05 re = 0,5')
    call test_parametros_invalidos()

    write(*, '(a, 1x, i0)') 'falhas', failures
    if (failures /= 0) error stop 1

contains

    subroutine check(condition, label)
        logical, intent(in) :: condition
        character(len=*), intent(in) :: label

        if (condition) then
            write(*, '(a, 1x, a)') 'ok', label
        else
            failures = failures + 1
            write(*, '(a, 1x, a)') 'FALHA', label
        end if
    end subroutine check

    logical function close_to(a, b)
        real(dp), intent(in) :: a(:, :), b(:, :)

        close_to = maxval(abs(a - b)) <= ATOL + RTOL * maxval(abs(b))
    end function close_to

    subroutine test_campo_constante()
        type(grid_type) :: grid
        type(poisson_fft_type) :: prepared
        real(dp), dimension(16, 16) :: u, v, p, un, vn, pn, phi
        integer :: stat

        call create_grid(1.0_dp, 1.0_dp, 16, 16, grid, stat)
        call prepare_poisson_fft(16, 16, grid%dx, grid%dy, prepared, stat)
        u = 1.0_dp
        v = 0.5_dp
        p = 2.0_dp
        call project_velocity(u, v, p, grid, 0.01_dp, 100.0_dp, prepared, un, vn, pn, phi, stat)
        call check(stat == PROJECTION_OK .and. close_to(un, u) .and. close_to(vn, v) &
                   .and. close_to(pn, p) .and. maxval(abs(phi)) <= ATOL, 'campo constante preservado')
    end subroutine test_campo_constante

    !> u_sol de função corrente nos vértices (validation._solenoidal).
    subroutine solenoidal(grid, u, v)
        type(grid_type), intent(in) :: grid
        real(dp), intent(out) :: u(:, :), v(:, :)
        real(dp), allocatable :: psi(:, :)
        real(dp) :: x, y
        integer :: i, j

        allocate(psi(grid%nx, grid%ny))
        do j = 1, grid%ny
            do i = 1, grid%nx
                x = 2 * PI * grid%x_primary(i) / grid%lx
                y = 2 * PI * grid%y_primary(j) / grid%ly
                psi(i, j) = 0.18_dp * sin(x) * cos(y) + 0.07_dp * cos(2 * x) * sin(y)
            end do
        end do
        do j = 1, grid%ny
            do i = 1, grid%nx
                u(i, j) = (psi(i, grid%ip_y(j)) - psi(i, j)) / grid%dy
                v(i, j) = -(psi(grid%ip_x(i), j) - psi(i, j)) / grid%dx
            end do
        end do
    end subroutine solenoidal

    subroutine test_campo_solenoidal_e_misto(lx, ly, nx, ny, dt, re, label)
        real(dp), intent(in) :: lx, ly, dt, re
        integer, intent(in) :: nx, ny
        character(len=*), intent(in) :: label
        type(grid_type) :: grid
        type(poisson_fft_type) :: prepared
        real(dp), dimension(nx, ny) :: u, v, p, un, vn, pn, phi, exact, gx, gy, lap, div
        real(dp) :: x, y, scale
        integer :: stat, i, j

        call create_grid(lx, ly, nx, ny, grid, stat)
        call prepare_poisson_fft(nx, ny, grid%dx, grid%dy, prepared, stat)
        call solenoidal(grid, u, v)
        do j = 1, ny
            do i = 1, nx
                x = 2 * PI * grid%x_secondary(i) / lx
                y = 2 * PI * grid%y_secondary(j) / ly
                p(i, j) = 2.0_dp + 0.2_dp * cos(x) * sin(y)
                exact(i, j) = sin(x) * cos(y) + 0.25_dp * cos(2 * x) * sin(y) + 0.5_dp * sin(y)
            end do
        end do
        exact = exact - sum(exact) / size(exact)

        call project_velocity(u, v, p, grid, dt, re, prepared, un, vn, pn, phi, stat)
        call check(stat == PROJECTION_OK .and. close_to(un, u) .and. close_to(vn, v) &
                   .and. maxval(abs(phi)) <= ATOL, label // ': solenoidal inalterado')

        call pressure_gradient(exact, grid, gx, gy, stat)
        call project_velocity(u + dt * gx, v + dt * gy, p, grid, dt, re, prepared, &
                              un, vn, pn, phi, stat)
        call laplacian(exact, grid, lap, stat)
        call check(stat == PROJECTION_OK .and. close_to(phi, exact), label // ': phi recuperado')
        call check(close_to(un, u) .and. close_to(vn, v), label // ': gradiente removido')
        call check(close_to(pn, p + exact - dt / (2 * re) * lap), label // ': pressao (12.55)')
        call divergence(un, vn, grid, div, stat)
        scale = maxval(abs(un)) / grid%dx + maxval(abs(vn)) / grid%dy
        call check(maxval(abs(div)) <= 1.0e-10_dp * max(1.0_dp, scale), &
                   label // ': divergencia apos a projecao')
    end subroutine test_campo_solenoidal_e_misto

    subroutine test_parametros_invalidos()
        type(grid_type) :: grid, other
        type(poisson_fft_type) :: prepared
        real(dp), dimension(16, 16) :: u, un, vn, pn, phi, zero
        real(dp) :: wrong(16, 8), nan
        integer :: stat

        call create_grid(1.0_dp, 1.0_dp, 16, 16, grid, stat)
        call create_grid(2.0_dp, 1.0_dp, 16, 16, other, stat)
        call prepare_poisson_fft(16, 16, grid%dx, grid%dy, prepared, stat)
        u = 0.0_dp
        zero = 0.0_dp
        nan = ieee_value(nan, ieee_quiet_nan)
        call project_velocity(u, u, u, grid, -0.01_dp, 100.0_dp, prepared, un, vn, pn, phi, stat)
        call check(stat == PROJECTION_ERR_PARAMETER, 'dt negativo')
        call project_velocity(u, u, u, grid, 0.01_dp, nan, prepared, un, vn, pn, phi, stat)
        call check(stat == PROJECTION_ERR_PARAMETER, 're NaN')
        call project_velocity(u, u, u, other, 0.01_dp, 100.0_dp, prepared, un, vn, pn, phi, stat)
        call check(stat == PROJECTION_ERR_PREPARED, 'Poisson de outra malha')
        wrong = 0.0_dp
        call project_velocity(u, u, wrong, grid, 0.01_dp, 100.0_dp, prepared, un, vn, pn, phi, stat)
        call check(stat == PROJECTION_ERR_DIMENSION, 'pressao de forma errada')
        u(3, 3) = nan
        call project_velocity(u, zero, zero, grid, 0.01_dp, 100.0_dp, prepared, &
                              un, vn, pn, phi, stat)
        call check(stat == PROJECTION_ERR_NONFINITE, 'u com NaN')
    end subroutine test_parametros_invalidos

end program test_projection
