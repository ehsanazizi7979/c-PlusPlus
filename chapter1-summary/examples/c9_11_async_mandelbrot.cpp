#include <complex>
#include <future>
#include <iostream>
#include <string>
#include <vector>
std::string render_row(int y,int width,int height){std::string row;for(int x=0;x<width;++x){std::complex<double> c{(x-width/2.0)*3.2/width,(y-height/2.0)*2.0/height},z{};int n=0;while(std::norm(z)<4&&n<30){z=z*z+c;++n;}row+=n==30?'#':(n>10?'+':(n>4?'.':' '));}return row;}
int main(){constexpr int w=48,h=16;std::vector<std::future<std::string>> rows;for(int y=0;y<h;++y)rows.push_back(std::async(std::launch::async,render_row,y,w,h));for(auto& row:rows)std::cout<<row.get()<<'\n';}
