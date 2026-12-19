// demo/11_chess_design.cpp — a runnable slice of the Chapter 4 chess design:
// abstraction (ChessBoard hides the grid), a ChessPiece class hierarchy
// (Rook/Pawn from the abstract base), and the TakeTurn sequence of Figure 4.8.
#include <iostream>
#include <memory>
#include <string>
#include <vector>
#include <cctype>

// --- Subsystem: ChessPiece (abstract base + derived classes, Figure 4.6) -----
class ChessBoard;
class ChessPiece {
public:
    explicit ChessPiece(bool white) : m_isWhite{white} {}
    virtual ~ChessPiece() = default;
    virtual std::string getName() const = 0;
    virtual bool checkMove(const ChessBoard& board, int fromX, int fromY,
                           int toX, int toY) const = 0;
    bool isWhite() const { return m_isWhite; }
protected:
    bool m_isWhite;
};

// --- Subsystem: ChessBoard (hides the 8x8 grid behind an interface) ---------
class ChessBoard {
public:
    ChessBoard() : m_pieces{} {}
    void setPieceAt(int x, int y, std::unique_ptr<ChessPiece> piece) {
        m_pieces[x][y] = std::move(piece);
    }
    const ChessPiece* getPieceAt(int x, int y) const {
        return m_pieces[x][y].get();
    }
    bool onBoard(int x, int y) const {
        return x >= 0 && x < 8 && y >= 0 && y < 8;
    }
    // Figure 4.8: ChessPiece::Move -> ChessBoard::SetPieceAt
    void movePiece(int fromX, int fromY, int toX, int toY) {
        m_pieces[toX][toY] = std::move(m_pieces[fromX][fromY]);
        m_pieces[fromX][fromY].reset();
    }
    void print() const {
        std::cout << "   a b c d e f g h\n";
        for (int y = 7; y >= 0; --y) {
            std::cout << " " << (y + 1) << " ";
            for (int x = 0; x < 8; ++x) {
                const ChessPiece* p = m_pieces[x][y].get();
                char c = '.';
                if (p) c = p->isWhite() ? p->getName()[0]
                                        : std::tolower(p->getName()[0]);
                std::cout << c << " ";
            }
            std::cout << " " << (y + 1) << "\n";
        }
        std::cout << "   a b c d e f g h\n";
    }
private:
    // The two-dimensional 8x8 grid of up to 32 ChessPieces (book, p203):
    //    std::unique_ptr<ChessPiece> m_pieces[8][8]{};
    std::unique_ptr<ChessPiece> m_pieces[8][8]{};
};

class Rook : public ChessPiece {
public:
    using ChessPiece::ChessPiece;
    std::string getName() const override { return "Rook"; }
    bool checkMove(const ChessBoard& board, int fromX, int fromY,
                   int toX, int toY) const override {
        if (fromX != toX && fromY != toY) return false;          // straight lines
        int dx = (toX > fromX) - (toX < fromX);
        int dy = (toY > fromY) - (toY < fromY);
        for (int x = fromX + dx, y = fromY + dy; x != toX || y != toY; x += dx, y += dy) {
            if (board.getPieceAt(x, y)) return false;            // path blocked
        }
        const ChessPiece* target = board.getPieceAt(toX, toY);
        return !target || target->isWhite() != isWhite();        // capture allowed
    }
};

class Pawn : public ChessPiece {
public:
    using ChessPiece::ChessPiece;
    std::string getName() const override { return "Pawn"; }
    bool checkMove(const ChessBoard& board, int fromX, int fromY,
                   int toX, int toY) const override {
        int dir = isWhite() ? 1 : -1;
        if (fromX == toX && toY == fromY + dir && !board.getPieceAt(toX, toY)) return true;
        return fromX == toX && fromY == (isWhite() ? 1 : 6) && toY == fromY + 2 * dir
               && !board.getPieceAt(toX, toY);                   // opening double step
    }
};

// --- TakeTurn: the Player/ChessBoard/ChessPiece sequence of Figure 4.8 ------
static bool takeTurn(ChessBoard& board, bool whiteTurn, int fromX, int fromY,
                     int toX, int toY) {
    const ChessPiece* piece = board.getPieceAt(fromX, fromY);    // GetPieceAt
    if (!piece || piece->isWhite() != whiteTurn) {
        std::cout << "  [alt] MoveNotAllowed: no " << (whiteTurn ? "white" : "black")
                  << " piece there.\n";
        return false;
    }
    if (!piece->checkMove(board, fromX, fromY, toX, toY)) {      // CheckMove
        std::cout << "  [alt] MoveNotAllowed: illegal move for " << piece->getName() << ".\n";
        return false;
    }
    std::cout << "  [alt] MoveAllowed: " << (whiteTurn ? "White " : "Black ")
              << piece->getName() << " takes the turn.\n";
    board.movePiece(fromX, fromY, toX, toY);                     // Move -> SetPieceAt
    return true;
}

int main() {
    ChessBoard board;
    board.setPieceAt(0, 1, std::make_unique<Pawn>(true));    // white pawns a2, b2
    board.setPieceAt(1, 1, std::make_unique<Pawn>(true));
    board.setPieceAt(0, 0, std::make_unique<Rook>(true));    // white rook a1
    board.setPieceAt(7, 7, std::make_unique<Rook>(false));   // black rook h8
    board.setPieceAt(3, 6, std::make_unique<Pawn>(false));   // black pawn d7

    std::cout << "Initial position:\n";
    board.print();

    std::cout << "\nTurn 1 (white): pawn a2 -> a4\n";
    takeTurn(board, true, 0, 1, 0, 3);
    std::cout << "\nTurn 2 (black): rook h8 -> a8  (rook takes? no - path empty)\n";
    takeTurn(board, false, 7, 7, 0, 7);
    std::cout << "\nTurn 3 (white): pawn a4 -> a5, then an illegal try...\n";
    takeTurn(board, true, 0, 3, 0, 4);
    takeTurn(board, true, 1, 1, 2, 2);   // pawn moving diagonally: not allowed

    std::cout << "\nPosition after the turns:\n";
    board.print();
    return 0;
}
