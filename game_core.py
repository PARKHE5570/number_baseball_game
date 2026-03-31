"""멀티플레이 숫자 야구 — 공유 서버 상태 (Streamlit/Colab 단일 프로세스)."""

from __future__ import annotations

import re
import threading
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

_lock = threading.Lock()
_rooms: Dict[str, "Room"] = {}


def _calc_strike_ball(guess: str, secret: str) -> Tuple[int, int]:
    strike = sum(1 for a, b in zip(guess, secret) if a == b)
    g_rest = [guess[i] for i in range(4) if guess[i] != secret[i]]
    s_rest = [secret[i] for i in range(4) if guess[i] != secret[i]]
    cg, cs = Counter(g_rest), Counter(s_rest)
    ball = sum(min(cg[d], cs[d]) for d in cg.keys())
    return strike, ball


def _valid_secret(s: str) -> Optional[str]:
    s = s.strip()
    if not re.fullmatch(r"[1-9]{4}", s):
        return None
    if len(set(s)) != 4:
        return None
    return s


@dataclass
class Player:
    name: str
    order: int
    secret: Optional[str] = None
    solved: bool = False
    first_solve_turn: Optional[int] = None


@dataclass
class Room:
    code: str
    max_players: int
    players: List[Player] = field(default_factory=list)
    turn_idx: int = 0
    turn_counter: int = 0
    log: List[str] = field(default_factory=list)

    def target_index(self, i: int) -> int:
        n = len(self.players)
        return (i + 1) % n

    def all_secrets_in(self) -> bool:
        return len(self.players) == self.max_players and all(p.secret for p in self.players)

    def all_solved(self) -> bool:
        n = len(self.players)
        if n < 2:
            return False
        return all(p.solved for p in self.players)

    def _next_guesser(self, start: int) -> int:
        n = len(self.players)
        for k in range(n):
            i = (start + k) % n
            if not self.players[i].solved:
                return i
        return start % n

    def current_guesser(self) -> int:
        return self._next_guesser(self.turn_idx)


def get_room(code: str) -> Optional[Room]:
    return _rooms.get(code.strip().upper())


def create_room(code: str, host_name: str, num_players: int) -> Tuple[bool, str]:
    code = code.strip().upper()
    host_name = host_name.strip()
    if not code or len(code) < 2:
        return False, "방 코드는 2글자 이상으로 정해 주세요."
    if not host_name:
        return False, "닉네임을 입력하세요."
    if num_players < 2 or num_players > 4:
        return False, "인원은 2~4명만 가능합니다."
    with _lock:
        if code in _rooms:
            return False, f"코드 '{code}' 방이 이미 있습니다."
        r = Room(code=code, max_players=int(num_players))
        r.players.append(Player(name=host_name, order=0))
        r.log.append(f"[방 생성] 코드={code}, 인원={num_players}, 1번 닉네임={host_name}")
        _rooms[code] = r
    msg = (
        f"방 '{code}' 생성 완료. 당신은 1번입니다. "
        f"참가자에게 **참가자 입장** 페이지 링크와 방 코드를 알려 주세요. "
        f"현재 {len(r.players)}/{num_players}명 입장."
    )
    return True, msg


def join_room(code: str, name: str) -> Tuple[bool, str]:
    code = code.strip().upper()
    name = name.strip()
    if not code or not name:
        return False, "방 코드와 닉네임을 입력하세요."
    with _lock:
        r = _rooms.get(code)
        if not r:
            return False, "방을 찾을 수 없습니다."
        if any(p.name == name for p in r.players):
            return False, f"'{name}' 닉네임은 이미 이 방에 있습니다."
        if len(r.players) >= r.max_players:
            return False, "방이 가득 찼습니다."
        r.players.append(Player(name=name, order=len(r.players)))
        r.log.append(f"[입장] {len(r.players)}번 닉네임={name}")
    msg = f"'{code}' 방에 입장했습니다. 당신은 {len(r.players)}번입니다. ({len(r.players)}/{r.max_players})"
    return True, msg


def submit_secret(code: str, name: str, secret: str) -> Tuple[bool, str]:
    code = code.strip().upper()
    name = name.strip()
    v = _valid_secret(secret)
    if not v:
        return False, "비밀 번호: 1~9만 사용, 서로 다른 숫자 4자리"
    with _lock:
        r = _rooms.get(code)
        if not r:
            return False, "방 없음"
        pl = next((p for p in r.players if p.name == name), None)
        if not pl:
            return False, "이 방에 등록된 닉네임이 아닙니다."
        if len(r.players) < r.max_players:
            return False, f"아직 인원이 부족합니다. ({len(r.players)}/{r.max_players})"
        pl.secret = v
        r.log.append(f"[비밀 제출] 닉네임={name}")
        if r.all_secrets_in():
            r.turn_idx = r.current_guesser()
            g = r.players[r.turn_idx].name
            t = r.players[r.target_index(r.turn_idx)].name
            r.log.append(f"[시작] 닉네임={g} → 닉네임={t} 번호 맞추기 차례입니다.")
    msg = "비밀 번호가 저장되었습니다."
    if get_room(code) and get_room(code).all_secrets_in():
        msg += " 모든 사람 제출 완료 — 게임 시작!"
    return True, msg


def submit_guess(code: str, name: str, guess: str) -> Tuple[bool, str]:
    code = code.strip().upper()
    name = name.strip()
    g = _valid_secret(guess)
    if not g:
        return False, "추측: 1~9, 중복 없는 4자리로 입력하세요."
    with _lock:
        r = _rooms.get(code)
        if not r:
            return False, "방 없음"
        if not r.all_secrets_in():
            return False, "아직 비밀 번호 제출이 끝나지 않았습니다."
        if r.all_solved():
            return False, "게임 종료 — 모든 타깃이 맞혀졌습니다."
        pi = next((i for i, p in enumerate(r.players) if p.name == name), None)
        if pi is None:
            return False, "닉네임이 방에 없습니다."
        if r.players[pi].solved:
            return False, "이미 당신의 상대 번호를 맞혔습니다. 차례를 기다리세요."
        cur = r.current_guesser()
        if cur != pi:
            wh = r.players[cur].name
            return False, f"지금은 {wh}님 차례입니다."
        ti = r.target_index(pi)
        sec = r.players[ti].secret
        assert sec
        s, b = _calc_strike_ball(g, sec)
        r.turn_counter += 1
        line = f"[턴{r.turn_counter}] 닉네임={name} → 닉네임={r.players[ti].name}: {g}  ⇒  {s}S {b}B"
        r.log.append(line)
        msg = f"결과: {s} 스트라이크, {b} 볼"
        if s == 4:
            r.players[pi].solved = True
            if r.players[pi].first_solve_turn is None:
                r.players[pi].first_solve_turn = r.turn_counter
            r.log.append(f"★ 닉네임={name}님이 닉네임={r.players[ti].name}님의 번호를 맞혔습니다!")
            msg += f" — 맞혔습니다! {r.players[ti].name}님의 번호는 {sec}였습니다."
        if r.all_solved():
            r.log.append("[종료] 모든 플레이어의 상대가 번호를 맞혔습니다.")
            order_win = sorted(
                [p for p in r.players if p.first_solve_turn is not None],
                key=lambda x: x.first_solve_turn,
            )
            for rank, p in enumerate(order_win, 1):
                r.log.append(f"  {rank}등(가장 먼저 맞춤): 닉네임={p.name} (턴 {p.first_solve_turn})")
        else:
            r.turn_idx = (pi + 1) % len(r.players)
            r.turn_idx = r._next_guesser(r.turn_idx)
            ng = r.players[r.turn_idx].name
            nt = r.players[r.target_index(r.turn_idx)].name
            r.log.append(f"[다음] 닉네임={ng} → 닉네임={nt}")
    return True, msg


def board_text(code: str, name: str) -> str:
    r = get_room(code)
    if not r:
        return "(방이 없습니다)"
    lines = [f"방 {r.code}  ·  플레이어 {len(r.players)}/{r.max_players}", ""]
    for p in r.players:
        mark = "  ← 나" if p.name == name else ""
        sec = "제출 완료" if p.secret else "대기"
        st = "맞힘" if p.solved else "진행 중"
        lines.append(f"{p.order + 1}번  닉네임={p.name}  ·  비밀 {sec}  ·  {st}{mark}")
    lines.append("")
    if r.all_secrets_in() and not r.all_solved():
        cg = r.current_guesser()
        lines.append(
            f"지금 차례: 닉네임={r.players[cg].name}  →  맞출 상대: 닉네임={r.players[r.target_index(cg)].name}"
        )
    elif r.all_solved():
        lines.append("게임 종료")
    lines.append("")
    lines.append("— 로그 —")
    lines.extend(r.log[-40:])
    return "\n".join(lines)


def status_text(code: str, name: str) -> str:
    r = get_room(code)
    if not r:
        return "방 없음"
    pl = next((p for p in r.players if p.name == name), None)
    if not pl:
        return "이 닉네임은 방에 없습니다."
    if len(r.players) < r.max_players:
        return f"대기 중 ({len(r.players)}/{r.max_players}명). 인원이 모이면 비밀 번호를 제출하세요."
    if not r.all_secrets_in():
        mine = "제출함" if pl.secret else "미제출"
        return f"비밀 번호 단계 ({mine})"
    if r.all_solved():
        return "게임 종료 · 보드에서 순위 확인"
    cg = r.current_guesser()
    if cg == pl.order:
        tgt = r.players[r.target_index(pl.order)].name
        return f"당신 차례 · {tgt}님의 4자리를 맞춰 보세요"
    return f"{r.players[cg].name}님 차례 · 잠시 대기"
