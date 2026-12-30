#!/usr/bin/env python3
import random
from array import array


class Halt(Exception):
    pass


M = 32768  # 2**15


class Player:
    def __init__(self, vm, path=()):
        self.vm = vm
        self.inventory = []
        self.path = list(path)

    def autoplay(self):
        if self.path:
            return self.path.pop()
        i = -1
        while not self.vm._log[i].startswith("=="):
            i -= 1
        lines = self.vm._log[i:]
        room = lines[0]
        desc = lines[1]
        things = []
        exits = []
        mode = None
        for line in lines[2:]:
            if not line:
                continue
            if line == "What do you do?":
                continue
            if line.startswith("Things of interest here:"):
                mode = things
            elif line.split()[-1] in ("exits:", "exit:"):
                mode = exits
            elif line.startswith("- "):
                mode.append(line[2:])
            else:
                print(line)
        for thing in things:
            if thing not in self.inventory:
                self.inventory.append(thing)
                return f"take {thing}"
        if exits:
            return random.choice(exits)


class VM:

    def __init__(self, fname="challenge.bin"):
        with open(fname, "rb") as f:
            self.mem = array("H", f.read())
        self.i = 0  # instruction pointer
        self.reg = [0] * 8  # registers
        self.stack = []
        self._log = []  # gameplay print log
        self._path = []  # gaemplay action log
        self._outs = []  # output line buffer
        self._ins = []  # input line buffer
        self.ops = [
            (self.halt, 0),
            (self.set, 2),
            (self.push, 1),
            (self.pop, 1),
            (self.eq, 3),
            (self.gt, 3),
            (self.jmp, 1),
            (self.jt, 2),
            (self.jf, 2),
            (self.add, 3),
            (self.mult, 3),
            (self.mod, 3),
            (self.and_, 3),
            (self.or_, 3),
            (self.not_, 2),
            (self.rmem, 2),
            (self.wmem, 2),
            (self.call, 1),
            (self.ret, 0),
            (self.out, 1),
            (self.in_, 1),
            (self.noop, 0),
        ]
        self.log = []
        self.player = Player(vm=self)
        self.dbg = False

    def step(self):
        # get opcode at instruction pointer
        opcode = self.mem[self.i]
        # get op and number of arguments
        f, n_args = self.ops[opcode]
        args = self.mem[self.i + 1 : self.i + 1 + n_args]
        if self.dbg:
            print(f"{self.i}: {f.__name__} {list(args)}")
        f(*args)
        self.i += 1 + n_args

    def __repr__(self):
        return f"<VM ip={self.i:4d} reg={self.reg} stack={self.stack}>"

    def run(self):
        while True:
            try:
                self.step()
            except Halt:
                break

    def halt(self):
        """
        halt: 0
          stop execution and terminate the program
        """
        raise Halt

    def set(self, a, b):
        """
        set: 1 a b
          set register <a> to the value of <b>
        """
        if b >= M:
            b = self.reg[b - M]
        self.reg[a % M] = b

    def push(self, a):
        """
        push: 2 a
          push <a> onto the stack
        """
        if a >= M:
            a = self.reg[a - M]
        self.stack.append(a)

    def pop(self, a):
        """
        pop: 3 a
          remove the top element from the stack and write it into <a>
          empty stack = error
        """
        self.reg[a % M] = self.stack.pop()

    def eq(self, a, b, c):
        """
        eq: 4 a b c
          set <a> to 1 if <b> is equal to <c>; set it to 0 otherwise
        """
        if b >= M:
            b = self.reg[b - M]
        if c >= M:
            c = self.reg[c - M]
        self.reg[a % M] = 1 if b == c else 0

    def gt(self, a, b, c):
        """
        gt: 5 a b c
          set <a> to 1 if <b> is greater than <c>; set it to 0 otherwise
        """
        if b >= M:
            b = self.reg[b - M]
        if c >= M:
            c = self.reg[c - M]
        self.reg[a % M] = 1 if b > c else 0

    def jmp(self, a):
        """
        jmp: 6 a
          jump to <a>
        """
        if a >= M:
            a = self.reg[a - M]
        self.i = a - 2

    def jt(self, a, b):
        """
        jt: 7 a b
          if <a> is nonzero, jump to <b>
        """
        if a >= M:
            a = self.reg[a - M]
        if b >= M:
            b = self.reg[b - M]
        if a:
            self.i = b - 3

    def jf(self, a, b):
        """
        jf: 8 a b
          if <a> is zero, jump to <b>
        """
        if a >= M:
            a = self.reg[a - M]
        if b >= M:
            b = self.reg[b - M]
        if not a:
            self.i = b - 3

    def add(self, a, b, c):
        """
        add: 9 a b c
          assign into <a> the sum of <b> and <c> (modulo 32768)
        """
        if b >= M:
            b = self.reg[b - M]
        if c >= M:
            c = self.reg[c - M]
        self.reg[a % M] = (b + c) % M

    def mult(self, a, b, c):
        """
        mult: 10 a b c
          store into <a> the product of <b> and <c> (modulo 32768)
        """
        if b >= M:
            b = self.reg[b - M]
        if c >= M:
            c = self.reg[c - M]
        self.reg[a % M] = (b * c) % M

    def mod(self, a, b, c):
        """
        mod: 11 a b c
          store into <a> the remainder of <b> divided by <c>
        """
        if b >= M:
            b = self.reg[b - M]
        if c >= M:
            c = self.reg[c - M]
        self.reg[a % M] = b % c

    def and_(self, a, b, c):
        """
        and: 12 a b c
          stores into <a> the bitwise and of <b> and <c>
        """
        if b >= M:
            b = self.reg[b - M]
        if c >= M:
            c = self.reg[c - M]
        self.reg[a % M] = b & c

    def or_(self, a, b, c):
        """
        or: 13 a b c
          stores into <a> the bitwise or of <b> and <c>
        """
        if b >= M:
            b = self.reg[b - M]
        if c >= M:
            c = self.reg[c - M]
        self.reg[a % M] = b | c

    def not_(self, a, b):
        """
        not: 14 a b
          stores 15-bit bitwise inverse of <b> in <a>
        """
        if b >= M:
            b = self.reg[b - M]
        self.reg[a % M] = M - 1 - b

    def rmem(self, a, b):
        """
        rmem: 15 a b
          read memory at address <b> and write it to <a>
        """
        if b >= M:
            b = self.reg[b - M]
        self.reg[a % M] = self.mem[b]

    def wmem(self, a, b):
        """
        wmem: 16 a b
          write the value from <b> into memory at address <a>
        """
        if a >= M:
            a = self.reg[a - M]
        if b >= M:
            b = self.reg[b - M]
        self.mem[a] = b

    def call(self, a):
        """
        call: 17 a
          write the address of the next instruction to the stack and jump to <a>
        """
        if a >= M:
            a = self.reg[a - M]
        self.stack.append(self.i + 2)
        self.i = a - 2

    def ret(self):
        """
        ret: 18
          remove the top element from the stack and jump to it; empty stack = halt
        """
        self.i = self.stack.pop() - 1

    def out(self, a):
        """
        out: 19 a
          write the character represented by ascii code <a> to the terminal
        """
        if a >= M:
            a = self.reg[a - M]
        self._outs.append(chr(a))
        if self._outs[-1] == "\n":
            line = "".join(self._outs)
            print(line, end="")
            self._log.append(line.rstrip("\n"))
            self._outs.clear()

    def in_(self, a):
        """
        in: 20 a
          read a character from the terminal and write its ascii code to <a>
        """
        if not self._ins:
            s = None
            while not s:
                if self.player.path:
                    s = self.player.autoplay()
                if s:
                    print(s)
                else:
                    s = input("> ")
                if s == "dbg":
                    # self.dbg = not self.dbg
                    # print(f"DEBUG {self.dbg}")
                    import IPython; IPython.embed()
                    s = ""
                elif s == "patch":
                    print("before patch", self.reg)
                    # self.reg[0] = 6
                    self.reg[7] = 25734
                    self.mem[5511] = 21
                    self.mem[5512] = 21
                    self.mem[5517] = 7
                    print("after patch", self.reg)
                    s = "use teleporter"
                elif s.startswith("r7="):
                    val = int(s[3:] or 25734)
                    self.reg[7] = val
                    print(vm)
                    s = ""
                elif s.startswith("setmem"):
                    _setmem, address, val = s.split()
                    self.mem[int(address)] = int(val)
                    s = ""
                elif s == "quit":
                    raise Halt
            self._ins.append("\n")
            self._ins += reversed(s)
            self._path.append(s)
        self.reg[a % M] = ord(self._ins.pop())

    def noop(self):
        """
        noop: 21
          no operation
        """
        pass


vm = VM()
path = [
    "take tablet",
    "south",
    "north",
    "south",
    "north",
    "doorway",
    "south",
    "doorway",
    "north",
    "north",
    "south",
    "north",
    "north",
    "south",
    "south",
    "doorway",
    "north",
    "south",
    "north",
    "north",
    "south",
    "south",
    "doorway",
    "south",
    "south",
    "north",
    "doorway",
    "north",
    "north",
    "bridge",
    "continue",
    "down",
    "east",
    "take empty lantern",
    "west",
    "west",
    "passage",
    "ladder",
    "west",
    "south",
    "north",
    "take can",
    "use can",
    "use lantern",
    "west",
    "ladder",
    "darkness",
    "continue",
    "west",
    "west",
    "west",
    "west",
    "east",
    "west",
    "north",
    "take red coin",
    "north",
    "south",
    "north",
    "east",
    "take",
    "take concave coin",
    "west",
    "west",
    "take blue coin",
    "east",
    "north",
    "east",
    "down",
    "take corroded coin",
    "up",
    "west",
    "west",
    "up",
    "take shiny coin",
    "down",
    "east",
    "take red coin",
    "take corroded coin",
    "take shiny coin",
    "take concave coin",
    "take blue coin",
    "use blue coin",
    "use red coin",
    "use shiny coin",
    "use concave coin",
    "use corroded coin",
    "north",
    "take teleporter",
    "use teleporter",
    "take business card",
    "take strange book",
    "look strange book",
]
vm.player.path = path[::-1]
vm.run()

# print(vm.player.inventory)
# print(vm._path)

# _ + _ * _^2 + _^3 - _ = 399
# 9,2,5,7,3

# blue coin 9
# red coin 2
# shiny coin 5
# concave coin 7
# corroded coin 3

"""
          vault (30)
 *  8  -  1
 4  * 11  *
 +  4  - 18
22  -  9  *

orb
"""
