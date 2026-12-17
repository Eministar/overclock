#include <algorithm>
#include <chrono>
#include <iostream>
#include <random>
#include <string>
#include <vector>
#include <cctype>
#include "candidate.inc"

__declspec(noinline) int reference(std::string value) {
    for(auto& c:value) c=static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
    if(value=="true") value="1";
    if(value=="false") value="0";
    try {return std::stoi(value);} catch(const std::exception&) {return -77;}
}
__declspec(noinline) int optimized(const std::string& value) {
    auto fast=candidate(value);
    return fast<0 ? reference(value) : fast;
}
int main() {
    std::mt19937 rng(1731);
    std::vector<std::string> input{"", "tRue","-001","False","0xFF"," 008","2147483648","999999999","0000000000",std::string("20\0x",4)};
    for(int i=0;i<10000;i++){
        std::string s;
        const int n=rng()%19;
        for(int j=0;j<n;j++) s+=char((i%2)?('0'+rng()%10):(1+rng()%127));
        input.push_back(s);
    }
    for(auto& v:input) if(reference(v)!=optimized(v)) return 1;
    std::vector<std::string> values;
    for(int i=0;i<128;i++) values.push_back(std::to_string(rng()%1000000000));
    std::cout<<"round,variant,ns,checksum\n";
    for(int i=0;i<16;++i) {
        bool fast=i%4==1||i%4==2;
        auto t=std::chrono::steady_clock::now();
        long long sum=0;
        for(int j=0;j<250000;++j) {
            const auto& s=values[j%128];
            sum+=fast?optimized(s):reference(s);
        }
        auto elapsed=std::chrono::duration<double,std::nano>(std::chrono::steady_clock::now()-t).count();
        std::cout<<i<<','<<(fast?'H':'G')<<','<<elapsed/250000<<','<<sum<<'\n';
    }
}
