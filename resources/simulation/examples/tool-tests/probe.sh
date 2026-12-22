#!/bin/sh
# Input: clean checkout of ange-yaghi/engine-sim 85f7c3b959a908ed5232ede4f1a4ac7eafe6b630.
# Only a temporary copy is changed. GNU g++ and sed on Linux.
set -eu
src=${1:?pass checkout path}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -r "$src/include" "$src/src" "$tmp/"
cd "$tmp"
sed -i 's/const Mix \&mix = {}/const Mix \&mix/g' include/gas_system.h
cat > main.cpp <<'CPP'
#include "src/gas_system.cpp"
#include "src/utilities.cpp"
#include <cstdio>
int main(){
  puts("steps,volume_ratio,pressure_Pa,analytical_Pa,error_percent,net_gas_force_N");
  const double A=std::acos(-1)*0.080*0.080/4;
  const double p=100000, R=10, V=0.00025;
  const double exact=p*std::pow(R,1.4);
  const GasSystem::Mix mix{};
  for(int n : {45,90,180,360,720,1440}){
    GasSystem s;
    s.initialize(p,V,300,mix,5);
    for(int i=1;i<=n;++i) {
      const double angle=std::acos(-1)*i/n;
      s.setVolume(V/R+0.5*(V-V/R)*(1+std::cos(angle)));
    }
    std::printf("%d,%.1f,%.3f,%.3f,%.5f,%.3f\n",n,R,s.pressure(),exact,
             100*(s.pressure()/exact-1),A*(s.pressure()-p));
  }
}
CPP
g++ -O2 -std=c++17 -include initializer_list main.cpp -o probe
./probe
