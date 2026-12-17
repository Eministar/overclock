#include <chrono>
#include <string>
#include <iostream>
#include <vector>
#include <stdexcept>
using namespace std;

__declspec(noinline) size_t visit(const string& key) {
    return hash<string>{}(key);
}
__declspec(noinline) size_t reference(const string& name) {
    size_t result=0;
    if(name.find("__cfx_nui:")!=0)
        for(const auto& key:{string{"*"},name}) result=result*31+visit(key);
    return result;
}
__declspec(noinline) size_t candidate(const string& name) {
    if(name.compare(0,10,"__cfx_nui:")==0) return 0;
    static const string wildcard{"*"};
    auto result=visit(wildcard);
    return result*31+visit(name);
}
int main(){
    vector<string> names={"","*","__cfx_nui:","X__cfx_nui:",string("a\0b",3),"__cfx_nui","oc:tick","inventory:server:updateItem","framework:player:load:complete"};
    for(auto& n:names) if(reference(n)!=candidate(n)) throw logic_error("mismatch");
    cout<<"length,round,variant,ns_per_dispatch,checksum\n";
    for(auto& n:names) {
        for(int i=0;i<16;++i) {
            bool b=(i%4==1 || i%4==2);
            auto fn=b?candidate:reference;
            size_t sum=0;
            auto t=chrono::steady_clock::now();
            for(int j=0;j<250000;++j) sum+=fn(n);
            double ns=chrono::duration<double,nano>(chrono::steady_clock::now()-t).count();
            cout<<n.size()<<','<<i<<','<<(b?'B':'A')<<','<<ns/250000<<','<<sum<<'\n';
        }
    }
}
