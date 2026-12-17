#include <algorithm>
#include <complex>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
int main(){
    constexpr int width=64,height=20,max_iter=40;
    std::vector<int> index(static_cast<std::size_t>(width*height));std::iota(index.begin(),index.end(),0);
    std::string pixels(index.size(),' ');
    std::transform(index.begin(),index.end(),pixels.begin(),[](int i){
        const int x=i%width,y=i/width;
        const std::complex<double> c{(x-width/2.0)*4.0/width,(y-height/2.0)*2.2/height};
        std::complex<double> z{};int n=0;
        while(std::norm(z)<=4.0&&n<max_iter){z=z*z+c;++n;}
        constexpr char shades[]=" .:-=+*#%@";
        return shades[(n==max_iter)?9:static_cast<int>(n*9/max_iter)];
    });
    for(int y=0;y<height;++y)std::cout<<pixels.substr(static_cast<std::size_t>(y*width),width)<<'\n';
}
