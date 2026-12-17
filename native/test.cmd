@echo off
call "%ProgramFiles(x86)%\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" || exit /b 1
cl /nologo /EHsc /std:c++17 /O2 native\dispatch.cpp /Fo:target\dispatch.obj /Fe:target\dispatch.exe || exit /b 1
target\dispatch.exe > target\dispatch.csv
