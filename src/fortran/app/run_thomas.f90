! Executa Thomas convencional ou periódico sobre dados gravados pelo Python (10.3).
!
! Uso: run_thomas <sistema.nml> <entrada.bin> <saida.bin>
!   sistema.nml: &sistema algoritmo='convencional'|'periodico', tipo='real'|'complexo', n, m /
!   entrada.bin: stream float64 com a, b, c e o lote de lados direitos (n, m) em
!                ordem Fortran; complexos intercalam parte real e imaginária,
!                como numpy.complex128.
!   saida.bin:   soluções (n, m) no mesmo formato, gravadas se stat = 0.
! Imprime "stat <código>" (códigos de linear_solvers_mod). Erros de uso ou de
! leitura terminam com error stop 2. É infraestrutura de validação, não
! faz parte do núcleo numérico.
program run_thomas
    use precision_mod, only: dp
    use linear_solvers_mod
    implicit none

    character(len=256) :: arquivo_nml, arquivo_entrada, arquivo_saida
    character(len=16) :: algoritmo, tipo
    integer :: n, m, na, unidade, stat, ios, j
    real(dp), allocatable :: a(:), b(:), c(:), d(:, :), x(:, :)
    complex(dp), allocatable :: dz(:, :), xz(:, :)
    type(tridiagonal_factors) :: fatores
    type(cyclic_factors) :: fatores_periodicos
    namelist /sistema/ algoritmo, tipo, n, m

    if (command_argument_count() /= 3) error stop 2
    call get_command_argument(1, arquivo_nml)
    call get_command_argument(2, arquivo_entrada)
    call get_command_argument(3, arquivo_saida)

    open(newunit=unidade, file=trim(arquivo_nml), status='old', action='read', iostat=ios)
    if (ios /= 0) error stop 2
    read(unidade, nml=sistema, iostat=ios)
    close(unidade)
    if (ios /= 0 .or. n < 1 .or. m < 1) error stop 2

    if (algoritmo == 'convencional') then
        na = n - 1
    else if (algoritmo == 'periodico') then
        na = n
    else
        error stop 2
    end if
    allocate(a(na), b(n), c(na))

    open(newunit=unidade, file=trim(arquivo_entrada), access='stream', form='unformatted', &
         status='old', action='read', iostat=ios)
    if (ios /= 0) error stop 2
    if (tipo == 'real') then
        allocate(d(n, m), x(n, m))
        read(unidade, iostat=ios) a, b, c, d
    else if (tipo == 'complexo') then
        allocate(dz(n, m), xz(n, m))
        read(unidade, iostat=ios) a, b, c, dz
    else
        error stop 2
    end if
    close(unidade)
    if (ios /= 0) error stop 2

    ! A preparação é feita uma vez e reutilizada para todas as colunas.
    if (algoritmo == 'convencional') then
        call prepare_thomas(a, b, c, fatores, stat)
        do j = 1, m
            if (stat /= THOMAS_OK) exit
            if (tipo == 'real') then
                call solve_thomas(fatores, d(:, j), x(:, j), stat)
            else
                call solve_thomas(fatores, dz(:, j), xz(:, j), stat)
            end if
        end do
    else
        call prepare_cyclic_thomas(a, b, c, fatores_periodicos, stat)
        if (stat == THOMAS_OK) then
            if (tipo == 'real') then
                call solve_cyclic_thomas_batch(fatores_periodicos, d, x, stat)
            else
                call solve_cyclic_thomas_batch(fatores_periodicos, dz, xz, stat)
            end if
        end if
    end if

    write(*, '(a, 1x, i0)') 'stat', stat
    if (stat /= THOMAS_OK) stop

    open(newunit=unidade, file=trim(arquivo_saida), access='stream', form='unformatted', &
         status='replace', action='write', iostat=ios)
    if (ios /= 0) error stop 2
    if (tipo == 'real') then
        write(unidade) x
    else
        write(unidade) xz
    end if
    close(unidade)
end program run_thomas
