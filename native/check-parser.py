from pathlib import Path
src=Path('upstream/code/components/citizen-scripting-core/src/ConsoleScriptFunctions.cpp').read_text()
a=src.index('if (!varVal.empty() && varVal.size() <= 9)')
b=src.index('if (decimal)',a)
Path('target/candidate.inc').write_text('int candidate(const std::string& varVal){\n'+src[a:b]+'if(decimal) return value; } return -1;}')
