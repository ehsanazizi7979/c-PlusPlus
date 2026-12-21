// From: Booch et al., Object-Oriented Analysis and Design with Applications (2nd ed.)
// Appendix A, pp. 548-549 — the Shape hierarchy example, transcribed as printed.
Struct Point {
      int x;
      int y;
};
class Shape {
public:
      Shape();
      void setCenter(Point p);
      virtual void draw() = 0;
      Point center() const;
private:
      Point theCenter;
};
class Circle : public Shape {
public:
      Circle();
      void setRadius(int r);
      virtual void draw();
      int radius() const;
private:
      int theRadius;
};
class Rectangle : public Shape {
public:
      Rectangle();
      void setHeight(int h);
      void setWidth(int w);
      virtual void Draw();
      int height() const;
      int width() const;
private:
      int theHeight;
      int theWidth;
};
class SolidRectangle : public Rectangle {
public:
      virtual void draw();
};
