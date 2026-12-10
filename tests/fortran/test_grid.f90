! Testes nativos da malha e dos índices periódicos (microetapa 10.4).
!
! Reproduz os casos de tests/test_grid.py com índices de base 1: o índice
! Python k corresponde ao índice Fortran k+1. As coordenadas são comparadas
! por igualdade exata, como no Python (assert_array_equal).
program test_grid
    use, intrinsic :: ieee_arithmetic, only: ieee_value, ieee_quiet_nan, ieee_positive_inf
    use precision_mod, only: dp, int64
    use grid_mod
    implicit none

    integer :: failures

    failures = 0
    call test_espacamentos_e_coordenadas()
    call test_posicoes_escalonadas_malha_64()
    call test_vizinhos_periodicos()
    call test_dimensoes_invalidas()
    call test_comprimentos_invalidos()
    call test_espacamento_que_arredonda_para_zero()
    call test_indice_periodico()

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

    logical function same_bits(a, b)
        real(dp), intent(in) :: a(:), b(:)

        same_bits = size(a) == size(b)
        if (same_bits) same_bits = all(transfer(a, [0_int64]) == transfer(b, [0_int64]))
    end function same_bits

    subroutine test_espacamentos_e_coordenadas()
        type(grid_type) :: grid
        integer :: stat

        call create_grid(2.0_dp, 3.0_dp, 4, 3, grid, stat)
        call check(stat == GRID_OK, 'malha 4x3 criada')
        call check(grid%nx == 4 .and. grid%ny == 3, 'nx e ny')
        call check(same_bits([grid%dx, grid%dy], [0.5_dp, 1.0_dp]), 'dx e dy')
        call check(same_bits(grid%x_primary, [0.0_dp, 0.5_dp, 1.0_dp, 1.5_dp]), 'x primario')
        call check(same_bits(grid%x_secondary, [0.25_dp, 0.75_dp, 1.25_dp, 1.75_dp]), &
                   'x secundario')
        call check(same_bits(grid%y_primary, [0.0_dp, 1.0_dp, 2.0_dp]), 'y primario')
        call check(same_bits(grid%y_secondary, [0.5_dp, 1.5_dp, 2.5_dp]), 'y secundario')
        call check(grid%x_secondary(4) < grid%lx .and. grid%y_secondary(3) < grid%ly, &
                   'sem extremo duplicado')
    end subroutine test_espacamentos_e_coordenadas

    !> Na malha 64x64 de [0,2)x[0,1), cada coordenada é (k-1)h ou (k-1/2)h.
    subroutine test_posicoes_escalonadas_malha_64()
        type(grid_type) :: grid
        integer :: stat, k

        call create_grid(2.0_dp, 1.0_dp, 64, 64, grid, stat)
        call check(stat == GRID_OK, 'malha 64x64 criada')
        call check(same_bits(grid%x_primary, [(real(k - 1, dp) * (2.0_dp / 64.0_dp), k = 1, 64)]), &
                   'x primario = (k-1) dx')
        ! dx e dy são potências de 2: a diferença centro - face é exata.
        call check(same_bits(grid%x_secondary - grid%x_primary, [(0.5_dp * grid%dx, k = 1, 64)]), &
                   'centros em x deslocados de meia celula')
        call check(same_bits(grid%y_secondary - grid%y_primary, [(0.5_dp * grid%dy, k = 1, 64)]), &
                   'centros em y deslocados de meia celula')
        call check(size(grid%x_primary) == 64 .and. size(grid%y_secondary) == 64, &
                   'n posicoes distintas por direcao')
    end subroutine test_posicoes_escalonadas_malha_64

    !> np.roll(f, -1)[i] = f[i+1] e np.roll(f, 1)[i] = f[i-1], com retorno.
    subroutine test_vizinhos_periodicos()
        type(grid_type) :: grid
        integer :: stat

        call create_grid(2.0_dp, 3.0_dp, 4, 3, grid, stat)
        call check(all(grid%ip_x == [2, 3, 4, 1]) .and. all(grid%im_x == [4, 1, 2, 3]), &
                   'vizinhos periodicos em x')
        call check(all(grid%ip_y == [2, 3, 1]) .and. all(grid%im_y == [3, 1, 2]), &
                   'vizinhos periodicos em y')
        call check(grid%ip_x(grid%im_x(1)) == 1 .and. grid%im_y(grid%ip_y(3)) == 3, &
                   'cantos: ida e volta')
    end subroutine test_vizinhos_periodicos

    subroutine test_dimensoes_invalidas()
        type(grid_type) :: grid
        integer :: stat

        call create_grid(1.0_dp, 1.0_dp, 2, 3, grid, stat)
        call check(stat == GRID_ERR_DIMENSION .and. grid%nx == 0, 'nx = 2 rejeitado')
        call create_grid(1.0_dp, 1.0_dp, 3, 2, grid, stat)
        call check(stat == GRID_ERR_DIMENSION .and. grid%ny == 0, 'ny = 2 rejeitado')
    end subroutine test_dimensoes_invalidas

    subroutine test_comprimentos_invalidos()
        type(grid_type) :: grid
        real(dp) :: nan, inf
        integer :: stat

        nan = ieee_value(nan, ieee_quiet_nan)
        inf = ieee_value(inf, ieee_positive_inf)
        call create_grid(0.0_dp, 1.0_dp, 4, 3, grid, stat)
        call check(stat == GRID_ERR_DOMAIN, 'Lx nulo')
        call create_grid(-1.0_dp, 1.0_dp, 4, 3, grid, stat)
        call check(stat == GRID_ERR_DOMAIN, 'Lx negativo')
        call create_grid(1.0_dp, inf, 4, 3, grid, stat)
        call check(stat == GRID_ERR_DOMAIN, 'Ly infinito')
        call create_grid(nan, 1.0_dp, 4, 3, grid, stat)
        call check(stat == GRID_ERR_DOMAIN, 'Lx NaN')
        call create_grid(nan, 1.0_dp, 2, 3, grid, stat)
        call check(stat == GRID_ERR_DOMAIN, 'comprimento verificado antes de nx')
    end subroutine test_comprimentos_invalidos

    subroutine test_espacamento_que_arredonda_para_zero()
        type(grid_type) :: grid
        integer :: stat

        call create_grid(tiny(1.0_dp) * epsilon(1.0_dp), 1.0_dp, 4, 3, grid, stat)
        call check(stat == GRID_ERR_SPACING .and. grid%nx == 0, 'dx subnormal arredonda a zero')
    end subroutine test_espacamento_que_arredonda_para_zero

    !> periodic_index(k) Python = periodic_index(k+1) Fortran - 1.
    subroutine test_indice_periodico()
        integer :: r, stat
        logical :: ok
        integer :: k, n

        call periodic_index(0, 4, r, stat)
        call check(stat == GRID_OK .and. r == 4, 'indice -1 (Python) -> 3 (Python)')
        call periodic_index(5, 4, r, stat)
        call check(r == 1, 'indice n -> 0')
        call periodic_index(0, 3, r, stat)
        call check(r == 3, 'indice -1 em ny = 3')
        call periodic_index(10, 4, r, stat)
        call check(r == 2, 'indice 9 -> 1')
        ok = .true.
        do n = 3, 7
            do k = -20, 20
                call periodic_index(k + 1, n, r, stat)
                ok = ok .and. stat == GRID_OK .and. r - 1 == modulo(k, n)
            end do
        end do
        call check(ok, 'equivale a k % n para k em [-20, 20]')
        call periodic_index(1, 2, r, stat)
        call check(stat == GRID_ERR_DIMENSION, 'periodo 2 rejeitado')
    end subroutine test_indice_periodico

end program test_grid
