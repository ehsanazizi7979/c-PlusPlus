// Ch.13 — the high-rise elevator simulation as a state machine (pp. 658-675)
#include <iostream>
#include <string>
using namespace std;

enum State { IDLE, DOORS_OPEN, MOVING_UP, MOVING_DOWN, EMERGENCY };
const char* name(State s) {
    switch (s) {
        case IDLE: return "Idle";
        case DOORS_OPEN: return "DoorsOpen";
        case MOVING_UP: return "MovingUp";
        case MOVING_DOWN: return "MovingDown";
        case EMERGENCY: return "Emergency";
    }
    return "?";
}

class Elevator {
    State state;          // current state - the diagram of p. 675, in code
    int floor;
public:
    Elevator() : state(IDLE), floor(1) {}
    void event(const string& e) {
        State prev = state;
        // transitions: event + guard -> new state (the state diagram, p. 675)
        if (e == "call"   && state == IDLE)        state = DOORS_OPEN;
        else if (e == "close" && state == DOORS_OPEN)  state = IDLE;
        else if (e == "up"    && state == IDLE)    { state = MOVING_UP;  floor++; }
        else if (e == "down"  && state == IDLE)    { state = MOVING_DOWN; floor--; }
        else if (e == "arrive" && state == MOVING_UP)   state = DOORS_OPEN;
        else if (e == "arrive" && state == MOVING_DOWN) state = DOORS_OPEN;
        else if (e == "alarm")                     state = EMERGENCY;
        else if (e == "reset" && state == EMERGENCY) state = IDLE;
        else { cout << "  [" << e << "] ignored in state " << name(state) << endl; return; }
        cout << "  " << name(prev) << " --" << e << "--> " << name(state)
             << "  (floor " << floor << ")" << endl;
    }
};

int main() {
    cout << "ELEV run:" << endl;
    Elevator e;
    e.event("call");        // Idle -> DoorsOpen
    e.event("close");       // DoorsOpen -> Idle
    e.event("up");          // Idle -> MovingUp
    e.event("arrive");      // MovingUp -> DoorsOpen
    e.event("close");
    e.event("alarm");       // any -> Emergency
    e.event("up");          // guarded: ignored while Emergency
    e.event("reset");       // Emergency -> Idle
    return 0;
}
