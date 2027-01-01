"""无声课堂演示。预计 16 秒，含 3 秒思考。"""
from manim import *


class BinaryCarry(Scene):
    def construct(self):
        self.camera.background_color = "#101C31"
        gold, mint = "#FFD166", "#60EAC7"

        def label(s, size=36, color=WHITE):
            return Text(s, font="Microsoft YaHei", font_size=size, color=color)

        def point(i, y):
            return RIGHT * ((1.5 - i) * 1.55) + UP * y

        a, b = 7, 1
        title = label("二进制进位    7 + 1", 44).shift(UP * 3.25)
        weights = VGroup(*[label(str(2**i), 26, GREY_B).move_to(point(i, 2.25))
                           for i in range(4)])
        weights.add(label("位值", 25, GREY_B).move_to(point(4, 2.25)))
        rows = VGroup(*[label(str((n >> i) & 1), 48).move_to(point(i, y))
                        for n, y in [(a, 0.75), (b, -0.22)] for i in range(4)])
        rows.add(label("+", 44).move_to(point(4, -0.22)))
        rule = Line(LEFT * 4.45 + DOWN * 0.85, RIGHT * 3.1 + DOWN * 0.85)
        caption = label("从最右边开始加，哪几位会进位？").shift(DOWN * 2.95)
        self.play(FadeIn(VGroup(title, weights, rows, rule, caption)), run_time=1)
        self.wait(3)

        box = RoundedRectangle(width=1.15, height=3.9, corner_radius=0.14,
                               color=gold, stroke_width=3).move_to(point(0, 0))
        carry, result, marker = 0, 0, None
        for i in range(4):
            x, y = (a >> i) & 1, (b >> i) & 1
            total = x + y + carry
            terms = f"{x} + {y}" + (" + 1" if carry else "")
            carry, digit = divmod(total, 2)
            result += digit << i
            note = f"{terms} = {total:b}，写 {digit}" + ("，向左进 1" if carry else "")
            focus = Create(box) if i == 0 else box.animate.move_to(point(i, 0))
            self.play(focus, Transform(caption, label(note).move_to(caption)), run_time=0.5)
            answer = label(str(digit), 48, mint).move_to(point(i, -1.43))
            self.play(FadeIn(answer), *([FadeOut(marker)] if marker is not None else []),
                      run_time=0.5)
            if carry:
                marker = label("1", 34, gold).move_to(point(i, 1.57))
                self.play(FadeIn(marker), run_time=0.3)
                self.play(marker.animate.move_to(point(i + 1, 1.57)), run_time=0.7)
            self.wait(0.5)

        assert result == a + b and carry == 0
        conclusion = label(f"二进制 {result:04b}，就是十进制 {result}", 40, mint)
        self.play(FadeOut(box), Transform(caption, conclusion.move_to(caption)), run_time=1)
        self.wait(2)
