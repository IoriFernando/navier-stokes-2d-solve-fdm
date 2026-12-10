! Teste das propriedades de real(dp), complex(dp) e dos inteiros (microetapa 10.2).
!
! Cada linha "chave valor" é lida por experiments/fortran/validacao/valida_precisao.py
! e comparada com numpy.finfo(numpy.float64). Reais são impressos com 17
! algarismos significativos e também pelo padrão de bits (int64), que permite
! comparação exata. Qualquer falha encerra com código de saída 1.
program test_precision
    use, intrinsic :: ieee_arithmetic, only: ieee_support_datatype, ieee_support_inf, &
        ieee_support_nan, ieee_support_denormal, ieee_support_rounding, ieee_support_sqrt, &
        ieee_support_standard, ieee_get_rounding_mode, ieee_round_type, ieee_nearest, &
        ieee_value, ieee_positive_inf, ieee_quiet_nan, ieee_is_finite, ieee_is_nan, &
        ieee_is_normal, operator(==)
    use precision_mod, only: dp, int32, int64
    implicit none

    real(dp) :: x, inf, nan, subnormal
    complex(dp) :: z
    integer(int32) :: i4
    integer(int64) :: i8
    type(ieee_round_type) :: rounding
    integer :: failures

    failures = 0
    x = 1.0_dp
    z = (1.0_dp, 0.0_dp)
    i4 = 0_int32
    i8 = 0_int64

    ! Armazenamento e modelo de representação.
    call report_int('storage_size_real_dp', storage_size(x), 64)
    call report_int('storage_size_complex_dp', storage_size(z), 128)
    call report_int('storage_size_int32', storage_size(i4), 32)
    call report_int('storage_size_int64', storage_size(i8), 64)
    call report_int('kind_complex_igual_dp', merge(1, 0, kind(z) == dp), 1)
    call report_int('radix', radix(x), 2)
    call report_int('digits', digits(x), 53)
    call report_int('precision', precision(x), 15)
    call report_int('range', range(x), 307)
    call report_int('minexponent', minexponent(x), -1021)
    call report_int('maxexponent', maxexponent(x), 1024)
    call report_int('precision_complex', precision(z), 15)
    call report_int('huge_int32', int(huge(i4)), 2147483647)
    write(*, '(a, 1x, i0)') 'huge_int64', huge(i8)

    ! Valores extremos: comparados com o Python pelo padrão de bits.
    call report_real('epsilon', epsilon(x))
    call report_real('tiny', tiny(x))
    call report_real('huge', huge(x))
    call report_real('epsilon_complex', epsilon(real(z)))
    call report_real('literal_0_1_dp', 0.1_dp)
    call check(abs(epsilon(x) - 2.220446049250313e-16_dp) <= 1.0e-31_dp, 'epsilon')
    call check(ieee_is_finite(huge(x)) .and. ieee_is_normal(tiny(x)), 'huge/tiny finitos')

    ! Propriedades IEEE usadas pelo projeto: infinitos, NaN, subnormais e
    ! arredondamento ao mais próximo, como no NumPy.
    call report_logical('ieee_support_datatype', ieee_support_datatype(x), .true.)
    call report_logical('ieee_support_inf', ieee_support_inf(x), .true.)
    call report_logical('ieee_support_nan', ieee_support_nan(x), .true.)
    call report_logical('ieee_support_denormal', ieee_support_denormal(x), .true.)
    call report_logical('ieee_support_rounding_nearest', ieee_support_rounding(ieee_nearest, x), .true.)
    call report_logical('ieee_support_sqrt', ieee_support_sqrt(x), .true.)
    call ieee_get_rounding_mode(rounding)
    call report_logical('rounding_mode_nearest', rounding == ieee_nearest, .true.)
    inf = ieee_value(x, ieee_positive_inf)
    nan = ieee_value(x, ieee_quiet_nan)
    call report_logical('inf_nao_finito', .not. ieee_is_finite(inf), .true.)
    call report_logical('nan_detectado', ieee_is_nan(nan), .true.)
    ! Menor subnormal: 2**(minexponent - digits) = 2**(-1074).
    subnormal = scale(0.5_dp, minexponent(x) - digits(x) + 1)
    call report_real('menor_subnormal', subnormal)
    call check(subnormal > 0.0_dp .and. .not. ieee_is_normal(subnormal), 'subnormal')
    ! Informativo: o suporte completo ao padrão não é exigido pelo projeto.
    write(*, '(a, 1x, l1)') 'ieee_support_standard', ieee_support_standard(x)

    write(*, '(a, 1x, i0)') 'falhas', failures
    if (failures /= 0) error stop 1

contains

    subroutine check(condition, label)
        logical, intent(in) :: condition
        character(len=*), intent(in) :: label

        if (.not. condition) then
            failures = failures + 1
            write(*, '(a, 1x, a)') 'FALHA', label
        end if
    end subroutine check

    subroutine report_int(label, observed, expected)
        character(len=*), intent(in) :: label
        integer, intent(in) :: observed, expected

        write(*, '(a, 1x, i0)') label, observed
        call check(observed == expected, label)
    end subroutine report_int

    subroutine report_logical(label, observed, expected)
        character(len=*), intent(in) :: label
        logical, intent(in) :: observed, expected

        write(*, '(a, 1x, l1)') label, observed
        call check(observed .eqv. expected, label)
    end subroutine report_logical

    subroutine report_real(label, value)
        character(len=*), intent(in) :: label
        real(dp), intent(in) :: value

        ! transfer preserva os 64 bits; es25.17e3 dá 17 algarismos significativos.
        write(*, '(a, 1x, es25.17e3, 1x, i0)') label, value, transfer(value, 0_int64)
    end subroutine report_real

end program test_precision
