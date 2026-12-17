@echo off
setlocal
cd /d "%~dp0.."
call "%ProgramFiles(x86)%\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" || exit /b 1
python native\check-parser.py || exit /b 1
for %%F in (O1 O2) do (
 cl /nologo /EHsc /std:c++17 /%%F /Itarget native\parser_test.cpp /Fo:target\parser.obj /Fe:target\parser.exe || exit /b 1
 target\parser.exe > target\msvc-%%F.csv || exit /b 1
)
cl /nologo /EHsc /std:c++17 /O2 /GL /Itarget native\parser_test.cpp /Fo:target\parser.obj /Fe:target\parser.exe /link /LTCG || exit /b 1
target\parser.exe > target\msvc-LTCG.csv || exit /b 1
"%VCINSTALLDIR%Tools\Llvm\x64\bin\clang-cl.exe" /nologo /EHsc /std:c++17 /O2 /Itarget native\parser_test.cpp /Fotarget\parser.obj /Fetarget\parser.exe || exit /b 1
target\parser.exe > target\clang-O2.csv || exit /b 1
