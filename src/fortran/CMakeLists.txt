# Compilação da implementação Fortran (microetapa 10.2).
#
# Uso, a partir da raiz do repositório (um diretório de build por perfil):
#   cmake -S src/fortran -B build/debug   -G Ninja -DCMAKE_BUILD_TYPE=Debug
#   cmake -S src/fortran -B build/release -G Ninja -DCMAKE_BUILD_TYPE=Release
#   cmake --build build/debug --clean-first
#   ctest --test-dir build/debug --output-on-failure
cmake_minimum_required(VERSION 3.20)
project(navier_stokes_fortran LANGUAGES Fortran)

if(NOT CMAKE_Fortran_COMPILER_ID STREQUAL "GNU")
    message(FATAL_ERROR "As flags definidas na microetapa 10.2 são do GNU Fortran.")
endif()
if(NOT CMAKE_BUILD_TYPE MATCHES "^(Debug|Release)$")
    message(FATAL_ERROR "Use -DCMAKE_BUILD_TYPE=Debug ou -DCMAKE_BUILD_TYPE=Release.")
endif()

# As flags substituem as padrões do CMake para que cada perfil seja explícito.
# Sem -ffast-math ou -Ofast: a equivalência com o Python exige aritmética IEEE.
set(CMAKE_Fortran_FLAGS "")
set(CMAKE_Fortran_FLAGS_DEBUG
    "-std=f2008 -O0 -g -Wall -Wextra -Wimplicit-interface -fcheck=all -fbacktrace -ffpe-trap=invalid,zero,overflow")
set(CMAKE_Fortran_FLAGS_RELEASE "-std=f2008 -O3")

# Arquivos .mod ficam no diretório de build, fora do código-fonte.
set(CMAKE_Fortran_MODULE_DIRECTORY ${CMAKE_BINARY_DIR}/mod)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

set(TESTS_DIR ${CMAKE_CURRENT_SOURCE_DIR}/../../tests/fortran)

# Subconjunto complexo do fftpack (fortran-lang, commit 0fffe7c, MIT), usado
# pelo Poisson por FFT2. Ver third_party/fftpack/README.md. O código de
# terceiros usa implicit none(type, external) do Fortran 2018 e é compilado sem
# avisos próprios; os demais flags do perfil (sem -ffast-math) são mantidos.
set(FFTPACK_DIR ${CMAKE_CURRENT_SOURCE_DIR}/third_party/fftpack)
add_library(fftpack_third_party STATIC
    ${FFTPACK_DIR}/rk.f90
    ${FFTPACK_DIR}/zffti.f90 ${FFTPACK_DIR}/zfftf.f90 ${FFTPACK_DIR}/zfftb.f90
    ${FFTPACK_DIR}/cffti1.f90 ${FFTPACK_DIR}/cfftf1.f90 ${FFTPACK_DIR}/cfftb1.f90
    ${FFTPACK_DIR}/passf.f90 ${FFTPACK_DIR}/passf2.f90 ${FFTPACK_DIR}/passf3.f90
    ${FFTPACK_DIR}/passf4.f90 ${FFTPACK_DIR}/passf5.f90
    ${FFTPACK_DIR}/passb.f90 ${FFTPACK_DIR}/passb2.f90 ${FFTPACK_DIR}/passb3.f90
    ${FFTPACK_DIR}/passb4.f90 ${FFTPACK_DIR}/passb5.f90
)
target_compile_options(fftpack_third_party PRIVATE -std=f2018 -w)

# Módulos do núcleo numérico, na ordem do roteiro da etapa 10.
add_library(ns_fortran STATIC
    precision.f90
    linear_solvers.f90
    grid.f90
    operators.f90
    heat_explicit.f90
    adi.f90
    heat_implicit.f90
    reductions.f90
    poisson_fft.f90
    projection.f90
    convection.f90
    time_integration.f90
    predictor.f90
    navier_stokes.f90
    passive_scalar.f90
    case_diagnostics.f90
    initial_conditions.f90
)
target_link_libraries(ns_fortran PUBLIC fftpack_third_party)

enable_testing()

add_executable(test_precision ${TESTS_DIR}/test_precision.f90)
target_link_libraries(test_precision PRIVATE ns_fortran)
add_test(NAME test_precision COMMAND test_precision)

# Cada programa de teste nativo termina com error stop 1 se algum caso falhar.
foreach(teste IN ITEMS test_thomas test_cyclic_thomas test_grid test_operators test_heat_explicit test_adi test_poisson_fft test_projection test_predictor test_navier_stokes test_passive_scalar test_taylor_green test_initial_conditions)
    add_executable(${teste} ${TESTS_DIR}/${teste}.f90)
    target_link_libraries(${teste} PRIVATE ns_fortran)
    add_test(NAME ${teste} COMMAND ${teste})
endforeach()

# Executável de validação cruzada: lê dados gravados pelo Python (stream + namelist).
add_executable(run_thomas app/run_thomas.f90)
target_link_libraries(run_thomas PRIVATE ns_fortran)

# Validação cruzada dos componentes da etapa 10 (um ramo por rotina).
add_executable(run_component app/run_component.f90)
target_link_libraries(run_component PRIVATE ns_fortran)

# Casos físicos 1-4 com escalar passivo (microetapa 10.14).
add_executable(run_case app/run_case.f90)
target_link_libraries(run_case PRIVATE ns_fortran)
