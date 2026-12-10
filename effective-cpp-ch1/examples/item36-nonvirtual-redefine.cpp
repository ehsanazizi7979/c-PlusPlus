// Item 36 - Never redefine an inherited non-virtual function.
#include <iostream>

class B {
public:
    virtual ~B() = default;
    void mf()        { std::cout << "    B::mf (non-virtual)\n"; }
    virtual void vf(){ std::cout << "    B::vf (virtual)\n"; }
};
class D : public B {
public:
    void mf()        { std::cout << "    D::mf (redefinition!)\n"; }   // hides B::mf
    void vf() override { std::cout << "    D::vf\n"; }
};

int main() {
    D x;
    std::cout << "same object, two pointer types, non-virtual mf:\n";
    B* pB = &x;
    D* pD = &x;
    pB->mf();                      // statically bound: B::mf
    pD->mf();                      // statically bound: D::mf  -> two-faced object
    std::cout << "same object, virtual vf (dynamic binding, no surprise):\n";
    pB->vf();
    pD->vf();
    std::cout << "non-virtual = invariant over specialization: redefining it\n"
                 "contradicts is-a; make it virtual or don't derive publicly.\n";
}
