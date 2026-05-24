// ==========================================
// Fruit Ninja Web Version Core Engine
// ==========================================

// Web Audio API 기반의 효과음 합성 매니저 (에셋 파일 없이 즉시 신디사이저음 재생)
class SoundSynthManager {
  constructor() {
    this.ctx = null;
  }

  init() {
    if (!this.ctx) {
      this.ctx = new (window.AudioContext || window.webkitAudioContext)();
    }
    if (this.ctx.state === 'suspended') {
      this.ctx.resume();
    }
  }

  play(type) {
    this.init();
    if (!this.ctx) return;

    const now = this.ctx.currentTime;
    
    try {
      if (type === 'slice') {
        // 과일 베기: 짧고 가볍게 긁는 소리 (주파수 급강하)
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();
        osc.connect(gain);
        gain.connect(this.ctx.destination);

        osc.type = 'triangle';
        osc.frequency.setValueAtTime(800, now);
        osc.frequency.exponentialRampToValueAtTime(100, now + 0.12);

        gain.gain.setValueAtTime(0.3, now);
        gain.gain.exponentialRampToValueAtTime(0.01, now + 0.12);

        osc.start(now);
        osc.stop(now + 0.13);
      } else if (type === 'bomb') {
        // 일반 폭탄: 저음 폭발 노이즈
        const bufferSize = this.ctx.sampleRate * 0.4;
        const buffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
        const data = buffer.getChannelData(0);
        for (let i = 0; i < bufferSize; i++) {
          data[i] = Math.random() * 2 - 1;
        }

        const noise = this.ctx.createBufferSource();
        noise.buffer = buffer;

        const filter = this.ctx.createBiquadFilter();
        filter.type = 'lowpass';
        filter.frequency.setValueAtTime(250, now);
        filter.frequency.exponentialRampToValueAtTime(10, now + 0.35);

        const gain = this.ctx.createGain();
        gain.gain.setValueAtTime(0.6, now);
        gain.gain.exponentialRampToValueAtTime(0.01, now + 0.4);

        noise.connect(filter);
        filter.connect(gain);
        gain.connect(this.ctx.destination);

        noise.start(now);
      } else if (type === 'mega_bomb') {
        // 메가 폭탄: 깊고 긴 베이스 폭발음 + 사이렌
        const bufferSize = this.ctx.sampleRate * 0.8;
        const buffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
        const data = buffer.getChannelData(0);
        for (let i = 0; i < bufferSize; i++) {
          data[i] = Math.random() * 2 - 1;
        }

        const noise = this.ctx.createBufferSource();
        noise.buffer = buffer;

        const filter = this.ctx.createBiquadFilter();
        filter.type = 'lowpass';
        filter.frequency.setValueAtTime(350, now);
        filter.frequency.exponentialRampToValueAtTime(5, now + 0.7);

        const gain = this.ctx.createGain();
        gain.gain.setValueAtTime(0.9, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.75);

        noise.connect(filter);
        filter.connect(gain);
        gain.connect(this.ctx.destination);

        noise.start(now);
      } else if (type === 'special') {
        // 특수 아이템/황금 사과: 영롱한 띵~ 소리
        const osc1 = this.ctx.createOscillator();
        const osc2 = this.ctx.createOscillator();
        const gain = this.ctx.createGain();
        
        osc1.connect(gain);
        osc2.connect(gain);
        gain.connect(this.ctx.destination);

        osc1.type = 'sine';
        osc1.frequency.setValueAtTime(523.25, now); // C5
        osc1.frequency.setValueAtTime(659.25, now + 0.08); // E5

        osc2.type = 'triangle';
        osc2.frequency.setValueAtTime(783.99, now); // G5
        osc2.frequency.setValueAtTime(1046.50, now + 0.08); // C6

        gain.gain.setValueAtTime(0.25, now);
        gain.gain.exponentialRampToValueAtTime(0.01, now + 0.35);

        osc1.start(now);
        osc2.start(now);
        osc1.stop(now + 0.36);
        osc2.stop(now + 0.36);
      } else if (type === 'combo') {
        // 콤보 획득: 도레미파 상승 알림음
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();
        osc.connect(gain);
        gain.connect(this.ctx.destination);

        osc.type = 'sine';
        osc.frequency.setValueAtTime(392.00, now); // G4
        osc.frequency.setValueAtTime(523.25, now + 0.08); // C5
        osc.frequency.setValueAtTime(659.25, now + 0.16); // E5
        osc.frequency.setValueAtTime(783.99, now + 0.24); // G5

        gain.gain.setValueAtTime(0.3, now);
        gain.gain.exponentialRampToValueAtTime(0.01, now + 0.4);

        osc.start(now);
        osc.stop(now + 0.42);
      } else if (type === 'tick') {
        // 카운트다운 째깍째깍
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();
        osc.connect(gain);
        gain.connect(this.ctx.destination);

        osc.type = 'sine';
        osc.frequency.setValueAtTime(1000, now);
        gain.gain.setValueAtTime(0.15, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.05);

        osc.start(now);
        osc.stop(now + 0.06);
      } else if (type === 'start') {
        // 경기 시작 삐-!
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();
        osc.connect(gain);
        gain.connect(this.ctx.destination);

        osc.type = 'square';
        osc.frequency.setValueAtTime(880, now);
        gain.gain.setValueAtTime(0.2, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.25);

        osc.start(now);
        osc.stop(now + 0.26);
      } else if (type === 'hit') {
        // 보스 히트: 틱틱 타격음
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();
        osc.connect(gain);
        gain.connect(this.ctx.destination);

        osc.type = 'sawtooth';
        osc.frequency.setValueAtTime(220, now);
        osc.frequency.linearRampToValueAtTime(80, now + 0.08);

        gain.gain.setValueAtTime(0.25, now);
        gain.gain.exponentialRampToValueAtTime(0.01, now + 0.08);

        osc.start(now);
        osc.stop(now + 0.09);
      }
    } catch (e) {
      console.warn("오디오 재생 실패:", e);
    }
  }
}

// ------------------------------------------
// 궤적(Trail) 구현
// ------------------------------------------
class Trail {
  constructor() {
    this.points = [];
    this.maxAge = 0.25; // 잔상 수명 (초)
  }

  add(pos) {
    this.points.push({ x: pos.x, y: pos.y, time: performance.now() });
  }

  prune() {
    const now = performance.now();
    this.points = this.points.filter(p => (now - p.time) / 1000 < this.maxAge);
  }

  clear() {
    this.points = [];
  }

  *segments() {
    for (let i = 0; i < this.points.length - 1; i++) {
      yield [this.points[i], this.points[i + 1]];
    }
  }

  draw(ctx, colorStr) {
    if (this.points.length < 2) return;

    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    const now = performance.now();

    for (let i = 0; i < this.points.length - 1; i++) {
      const p1 = this.points[i];
      const p2 = this.points[i + 1];
      const age = (now - p1.time) / 1000;
      const lifeRatio = Math.max(0, 1 - age / this.maxAge);

      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.strokeStyle = colorStr;
      ctx.lineWidth = 14 * lifeRatio;
      ctx.globalAlpha = lifeRatio * 0.8;
      ctx.stroke();
    }
    ctx.restore();
  }
}

// ------------------------------------------
// 기하학 유틸리티 (선분-원 충돌 감지)
// ------------------------------------------
function lineIntersectsCircle(p1, p2, center, r) {
  const dx = p2.x - p1.x;
  const dy = p2.y - p1.y;
  const lenSq = dx * dx + dy * dy;
  if (lenSq === 0) {
    const d = Math.hypot(p1.x - center.x, p1.y - center.y);
    return d <= r;
  }

  // 투영 비율 t 계산
  let t = ((center.x - p1.x) * dx + (center.y - p1.y) * dy) / lenSq;
  t = Math.max(0, Math.min(1, t)); // 선분 내부 한정

  const nearestX = p1.x + t * dx;
  const nearestY = p1.y + t * dy;
  const dist = Math.hypot(center.x - nearestX, center.y - nearestY);
  return dist <= r;
}

// ------------------------------------------
// 과일 종류 및 엔티티
// ------------------------------------------
const FruitKinds = {
  apple: { name: "apple", color: "#dc3232", juice: "#dc323c", radius: 62, hasLeaf: true, highlight: "#ffc8c8" },
  orange: { name: "orange", color: "#f08c1e", juice: "#ffaa3c", radius: 64, hasLeaf: true, highlight: "#ffdca0" },
  watermelon: { name: "watermelon", color: "#28a046", juice: "#e6465a", radius: 80, hasLeaf: true, highlight: "#b4e6b4" },
  lemon: { name: "lemon", color: "#f0dc3c", juice: "#fff078", radius: 55, hasLeaf: true, highlight: "#fffff0" },
  pineapple: { name: "pineapple", color: "#e6c832", juice: "#fff082", radius: 72, hasLeaf: true, highlight: "#ffeb96" },
  bomb: { name: "bomb", color: "#1e1e1e", juice: "#ff5e14", radius: 58, hasLeaf: false, highlight: "#8c8c8c" },
  
  golden_apple: { name: "golden_apple", color: "#ffd700", juice: "#ffdc64", radius: 75, hasLeaf: true, highlight: "#ffffff" },
  ice_banana: { name: "ice_banana", color: "#50bcf0", juice: "#a0f0ff", radius: 70, hasLeaf: false, highlight: "#e6ffff" },
  frenzy_orange: { name: "frenzy_orange", color: "#ff4600", juice: "#ff8c00", radius: 72, hasLeaf: true, highlight: "#ffd264" },
  giant_watermelon: { name: "giant_watermelon", color: "#28a046", juice: "#e6465a", radius: 130, hasLeaf: true, highlight: "#b4e6b4" },
  giant_banana: { name: "giant_banana", color: "#ffd200", juice: "#ffe664", radius: 120, hasLeaf: false, highlight: "#ffffff" },
  giant_apple: { name: "giant_apple", color: "#e61e1e", juice: "#f03c50", radius: 120, hasLeaf: true, highlight: "#ffc8c8" },
  hourglass: { name: "hourglass", color: "#b46ee6", juice: "#c896ff", radius: 68, hasLeaf: false, highlight: "#e6d2ff" },
  mega_bomb: { name: "mega_bomb", color: "#b41414", juice: "#ff3232", radius: 75, hasLeaf: false, highlight: "#ff9696" }
};

class Fruit {
  constructor(x, y, vx, vy, kind) {
    this.x = x;
    this.y = y;
    this.vx = vx;
    this.vy = vy;
    this.kind = kind;
    this.radius = kind.radius;
    this.rot = Math.random() * Math.PI * 2;
    this.rotSpeed = Math.random() * 4 - 2;
    this.sliced = false;
    this.hp = ["giant_watermelon", "giant_banana", "giant_apple"].includes(kind.name) ? 100 : 1;
    this.hoverTime = 0.0;
  }

  isBomb() {
    return this.kind.name === "bomb";
  }

  update(dt, gravity) {
    if (["giant_watermelon", "giant_banana", "giant_apple"].includes(this.kind.name)) {
      // 보스는 화면 중앙 상단에 머무는 독특한 비행 기믹
      const targetX = 640.0;
      const targetY = 280.0;
      const dx = targetX - this.x;
      const dy = targetY - this.y;
      const dist = Math.hypot(dx, dy);

      if (dist > 5.0) {
        const speed = 450.0;
        this.x += (dx / dist) * speed * dt;
        this.y += (dy / dist) * speed * dt;
        this.rot += this.rotSpeed * dt;
      } else {
        this.x = targetX;
        this.hoverTime += dt;
        this.y = targetY + Math.sin(this.hoverTime * 5.0) * 15.0;
        this.rot += 0.8 * dt;
      }
    } else {
      // 일반 포물선 운동
      this.vy += gravity * dt;
      this.x += this.vx * dt;
      this.y += this.vy * dt;
      this.rot += this.rotSpeed * dt;
    }
  }

  offscreen(screenH) {
    return this.y - this.radius > screenH + 60;
  }

  crossedFloor(screenH) {
    return !this.sliced && this.y - this.radius > screenH + 30;
  }

  hitboxRadius() {
    return this.radius * 1.15;
  }

  draw(ctx) {
    ctx.save();
    ctx.translate(this.x, this.y);
    ctx.rotate(this.rot);

    const r = this.radius;

    if (this.kind.name === "bomb") {
      // 일반 폭탄 그리기
      ctx.beginPath();
      ctx.arc(0, 0, r, 0, Math.PI * 2);
      ctx.fillStyle = "#1e1e1e";
      ctx.fill();

      // 하이라이트
      ctx.beginPath();
      ctx.arc(-r / 3, -r / 3, r / 3, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(255,255,255,0.15)";
      ctx.fill();

      // 도화선
      ctx.beginPath();
      ctx.moveTo(r * 0.7, -r * 0.7);
      ctx.lineTo(r, -r - 6);
      ctx.strokeStyle = "#785028";
      ctx.lineWidth = 4;
      ctx.stroke();

      // 불꽃 데코
      ctx.beginPath();
      ctx.arc(r, -r - 6, 6, 0, Math.PI * 2);
      ctx.fillStyle = "#ffd700";
      ctx.fill();
    } 
    else if (this.kind.name === "mega_bomb") {
      // 메가 폭탄 그리기
      ctx.beginPath();
      ctx.arc(0, 0, r, 0, Math.PI * 2);
      ctx.fillStyle = "#b41414";
      ctx.fill();

      // 삐죽삐죽한 가시
      for (let angle = 0; angle < 360; angle += 45) {
        const rad = (angle * Math.PI) / 180;
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.lineTo(Math.cos(rad) * (r + 8), Math.sin(rad) * (r + 8));
        ctx.strokeStyle = "#b41414";
        ctx.lineWidth = 6;
        ctx.stroke();
      }

      ctx.beginPath();
      ctx.arc(0, 0, r - 10, 0, Math.PI * 2);
      ctx.fillStyle = "#1e1e1e";
      ctx.fill();

      ctx.beginPath();
      ctx.arc(0, 0, 15, 0, Math.PI * 2);
      ctx.fillStyle = "#ffd700";
      ctx.fill();
    } 
    else if (this.kind.name === "golden_apple") {
      // 황금 사과
      ctx.beginPath();
      ctx.arc(0, 0, r, 0, Math.PI * 2);
      ctx.fillStyle = "#ffd700";
      ctx.fill();

      ctx.beginPath();
      ctx.arc(r * 0.25, r * 0.25, r * 0.85, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(180, 140, 10, 0.5)";
      ctx.fill();

      // 하이라이트
      ctx.beginPath();
      ctx.arc(-r * 0.35, -r * 0.35, r * 0.25, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(255, 255, 255, 0.4)";
      ctx.fill();

      // 잎
      ctx.beginPath();
      ctx.ellipse(-6, -r - 2, 18, 12, 0.2, 0, Math.PI * 2);
      ctx.fillStyle = "#ffd700";
      ctx.fill();
    } 
    else if (this.kind.name === "ice_banana") {
      // 얼음 바나나
      ctx.beginPath();
      ctx.ellipse(0, 0, r, r * 0.5, 0, 0, Math.PI * 2);
      ctx.fillStyle = "#50bcf0";
      ctx.fill();

      ctx.beginPath();
      ctx.ellipse(15, -5, r * 0.7, r * 0.2, 0, 0, Math.PI * 2);
      ctx.fillStyle = "#c8f0ff";
      ctx.fill();
    } 
    else if (this.kind.name === "hourglass") {
      // 시간 연장 모래시계
      ctx.beginPath();
      ctx.moveTo(-25, -35); ctx.lineTo(25, -35);
      ctx.lineTo(6, 0); ctx.lineTo(-6, 0);
      ctx.closePath();
      ctx.fillStyle = "#c896ff";
      ctx.fill();

      ctx.beginPath();
      ctx.moveTo(-6, 0); ctx.lineTo(6, 0);
      ctx.lineTo(25, 35); ctx.lineTo(-25, 35);
      ctx.closePath();
      ctx.fillStyle = "#b46ee6";
      ctx.fill();

      // 모래
      ctx.beginPath();
      ctx.moveTo(-12, 18); ctx.lineTo(12, 18);
      ctx.lineTo(22, 33); ctx.lineTo(-22, 33);
      ctx.closePath();
      ctx.fillStyle = "#ffeb96";
      ctx.fill();
    }
    else {
      // 표준 과일류 (사과, 오렌지, 수박, 레몬, 파인애플)
      ctx.beginPath();
      ctx.arc(0, 0, r, 0, Math.PI * 2);
      ctx.fillStyle = this.kind.color;
      ctx.fill();

      // 섀도우 그라데이션
      ctx.beginPath();
      ctx.arc(r * 0.2, r * 0.2, r * 0.85, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(0, 0, 0, 0.18)";
      ctx.fill();

      // 하이라이트
      ctx.beginPath();
      ctx.arc(-r * 0.35, -r * 0.35, r * 0.25, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(255, 255, 255, 0.35)";
      ctx.fill();

      if (["watermelon", "giant_watermelon"].includes(this.kind.name)) {
        // 수박 줄무늬 데코
        ctx.beginPath();
        ctx.arc(0, 0, r, 0, Math.PI * 2);
        ctx.strokeStyle = "#1b732c";
        ctx.lineWidth = 8;
        ctx.stroke();

        ctx.beginPath();
        ctx.arc(0, 0, r - 6, 0, Math.PI * 2);
        ctx.strokeStyle = "#e1fae1";
        ctx.lineWidth = 3;
        ctx.stroke();

        ctx.beginPath();
        ctx.arc(0, 0, r - 10, 0, Math.PI * 2);
        ctx.fillStyle = "#e6465a";
        ctx.fill();

        // 수박 씨앗
        const nSeeds = this.kind.name === "giant_watermelon" ? 12 : 6;
        ctx.fillStyle = "#281e14";
        for (let i = 0; i < nSeeds; i++) {
          const ang = i * ((Math.PI * 2) / nSeeds);
          const sx = Math.cos(ang) * (r - 22);
          const sy = Math.sin(ang) * (r - 22);
          ctx.beginPath();
          ctx.arc(sx, sy, 3, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      if (this.kind.hasLeaf) {
        ctx.beginPath();
        ctx.ellipse(-6, -r - 4, 18, 12, 0.2, 0, Math.PI * 2);
        ctx.fillStyle = "#3c9646";
        ctx.fill();
      }
    }

    ctx.restore();

    // 보스 HP 바 렌더링
    if (["giant_watermelon", "giant_banana", "giant_apple"].includes(this.kind.name) && this.hp > 0 && !this.sliced) {
      const barW = 160;
      const barH = 18;
      const bx = this.x - barW / 2;
      const by = this.y - this.radius - 30;

      ctx.save();
      ctx.fillStyle = "#320a0a";
      ctx.beginPath();
      ctx.roundRect(bx, by, barW, barH, 4);
      ctx.fill();

      const fillW = barW * Math.max(0.0, Math.min(1.0, this.hp / 100.0));
      if (fillW > 0) {
        ctx.fillStyle = "#e62828";
        ctx.beginPath();
        ctx.roundRect(bx, by, fillW, barH, 4);
        ctx.fill();
      }

      ctx.strokeStyle = "#dcdcdc";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.roundRect(bx, by, barW, barH, 4);
      ctx.stroke();

      // HP 텍스트
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 13px Outfit, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(`${this.hp} / 100`, bx + barW / 2, by + barH / 2);
      ctx.restore();
    }
  }
}

class FruitHalf {
  constructor(x, y, vx, vy, kind, sliceAngle, side) {
    this.x = x;
    this.y = y;
    this.vx = vx;
    this.vy = vy;
    this.kind = kind;
    this.sliceAngle = sliceAngle;
    this.side = side; // +1 이면 위/왼쪽 조각, -1 이면 아래/오른쪽 조각
    this.rot = 0.0;
    this.rotSpeed = (Math.random() * 3 + 2) * (side > 0 ? 1 : -1);
    this.life = 1.4; // 수명
    this.maxLife = 1.4;
  }

  update(dt, gravity) {
    this.vy += gravity * dt;
    this.x += this.vx * dt;
    this.y += this.vy * dt;
    this.rot += this.rotSpeed * dt;
    this.life -= dt;
  }

  alive() {
    return this.life > 0;
  }

  offscreen(screenH) {
    return this.life <= 0 || this.y - 80 > screenH + 100;
  }

  draw(ctx) {
    if (this.life <= 0) return;

    ctx.save();
    ctx.translate(this.x, this.y);
    ctx.rotate(this.sliceAngle + this.rot);
    ctx.globalAlpha = Math.max(0, this.life / this.maxLife);

    const r = this.kind.radius;

    // 클리핑(clip) 영역을 정해 과일의 절반만 그리기
    ctx.beginPath();
    if (this.side > 0) {
      // 윗부분 절반
      ctx.rect(-r - 10, -r - 10, r * 2 + 20, r + 10);
    } else {
      // 아랫부분 절반
      ctx.rect(-r - 10, 0, r * 2 + 20, r + 10);
    }
    ctx.clip();

    // 임시로 Fruit와 유사하게 바디 그리기 (중앙 기준 0, 0)
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.fillStyle = this.kind.color;
    ctx.fill();

    // 단면 나무색 경계선 그리기
    ctx.beginPath();
    ctx.moveTo(-r, 0);
    ctx.lineTo(r, 0);
    ctx.strokeStyle = "#28140a";
    ctx.lineWidth = 3;
    ctx.stroke();

    ctx.restore();
  }
}

// ------------------------------------------
// 과즙 파티클 시스템
// ------------------------------------------
class Particle {
  constructor(x, y, vx, vy, color, size, life) {
    this.x = x;
    this.y = y;
    this.vx = vx;
    this.vy = vy;
    this.color = color;
    this.size = size;
    this.life = life;
    this.maxLife = life;
  }

  update(dt, gravity) {
    this.vy += gravity * dt;
    this.x += this.vx * dt;
    this.y += this.vy * dt;
    this.life -= dt;
  }

  draw(ctx) {
    if (this.life <= 0) return;
    ctx.save();
    ctx.globalAlpha = Math.max(0, this.life / this.maxLife);
    ctx.fillStyle = this.color;
    ctx.beginPath();
    ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }
}

class ParticleSystem {
  constructor(gravity = 900.0) {
    this.particles = [];
    this.gravity = gravity;
  }

  spawnSplash(pos, color, count = 20) {
    for (let i = 0; i < count; i++) {
      const angle = Math.random() * Math.PI * 2;
      const speed = Math.random() * 350 + 100;
      const vx = Math.cos(angle) * speed;
      const vy = Math.sin(angle) * speed - 150; // 약간 솟구치게
      const size = Math.random() * 5 + 3;
      const life = Math.random() * 0.6 + 0.4;
      this.particles.push(new Particle(pos.x, pos.y, vx, vy, color, size, life));
    }
  }

  spawnSparkSplash(pos, color, count = 10) {
    for (let i = 0; i < count; i++) {
      const angle = Math.random() * Math.PI * 2;
      const speed = Math.random() * 500 + 200;
      const vx = Math.cos(angle) * speed;
      const vy = Math.sin(angle) * speed;
      const size = Math.random() * 3 + 1;
      const life = Math.random() * 0.3 + 0.2;
      this.particles.push(new Particle(pos.x, pos.y, vx, vy, color, size, life));
    }
  }

  update(dt) {
    this.particles.forEach(p => p.update(dt, this.gravity));
    this.particles = this.particles.filter(p => p.life > 0);
  }

  draw(ctx) {
    this.particles.forEach(p => p.draw(ctx));
  }
}

// ------------------------------------------
// 텍스트 플로팅 이펙트
// ------------------------------------------
class FloatingText {
  constructor(x, y, text, color, vx, vy, life, size) {
    this.x = x;
    this.y = y;
    this.text = text;
    this.color = color;
    this.vx = vx;
    this.vy = vy;
    this.life = life;
    this.maxLife = life;
    this.size = size;
  }

  update(dt) {
    this.x += this.vx * dt;
    this.y += this.vy * dt;
    this.life -= dt;
  }

  draw(ctx) {
    if (this.life <= 0) return;
    ctx.save();
    ctx.globalAlpha = Math.max(0, this.life / this.maxLife);
    ctx.fillStyle = this.color;
    ctx.font = `bold ${this.size}px Outfit, sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(this.text, this.x, this.y);
    ctx.restore();
  }
}

// ------------------------------------------
// 게임 메인 클래스
// ------------------------------------------
class Game {
  constructor() {
    this.canvas = document.getElementById("game-canvas");
    this.ctx = this.canvas.getContext("2d");

    this.screenW = 1280;
    this.screenH = 720;
    this.GRAVITY = 1200.0;
    this.COMBO_WINDOW = 0.5;
    this.ROUND_DURATION = 30.0;

    this.fruits = [];
    this.halves = [];
    this.particles = new ParticleSystem(900.0);
    this.trails = Array.from({ length: 4 }, () => new Trail());

    this.state = "START_MENU"; // START_MENU, COUNTDOWN, PLAYING, GAME_OVER
    this.gameMode = "coop"; // solo, coop, versus
    this.countdownTimer = 5.0;
    this.countdownLastSeconds = 5;

    this.score = 0;
    this.scoreP1 = 0;
    this.scoreP2 = 0;
    this.highScore = 0;

    this.gameTimer = this.ROUND_DURATION;
    this.nextSpawn = 0;
    this.frenzyNextSpawn = 0;

    this.sliceTimesShared = [];
    this.sliceTimesP = [[], []];
    this.comboFlash = { count: 0, time: 0, playerId: 0 };

    this.freezeTimer = 0.0;
    this.frenzyTimer = 0.0;
    this.bossHitFlash = 0.0;

    // 화면 흔들림
    this.shakeTimer = 0.0;
    this.shakeIntensity = 0.0;
    this.shakeOffsetX = 0;
    this.shakeOffsetY = 0;

    this.stunTimes = [0, 0, 0, 0];
    this.popups = [];
    this.prevTips = [null, null, null, null];

    this.sounds = new SoundSynthManager();

    // 모드 선택 버튼 영역 (충돌체)
    this.menuButtons = [
      { x: 300, y: 460, r: 110, text: "1인 플레이", subtext: "30초 고득점 도전", mode: "solo", color: "#e64646" },
      { x: 640, y: 460, r: 110, text: "협동 파티", subtext: "시간 연장 & 합산", mode: "coop", color: "#e6b432" },
      { x: 980, y: 460, r: 110, text: "대결 매치", mode: "versus", subtext: "1대1 검기 경쟁", color: "#3296e6" }
    ];

    this.gameOverButtons = [
      { x: 640, y: 580, r: 110, text: "다시 하기", subtext: "동일 모드 재시작", mode: "restart", color: "#50dc64" }
    ];
  }

  reset(mode = "coop") {
    this.fruits = [];
    this.halves = [];
    this.particles.particles = [];
    this.trails.forEach(t => t.clear());

    this.gameMode = mode;
    this.score = 0;
    this.scoreP1 = 0;
    this.scoreP2 = 0;

    this.state = "COUNTDOWN";
    this.countdownTimer = 5.0;
    this.countdownLastSeconds = 5;
    this.gameTimer = this.ROUND_DURATION;

    const now = performance.now() / 1000;
    this.nextSpawn = now + 0.8;
    this.frenzyNextSpawn = 0;

    this.sliceTimesShared = [];
    this.sliceTimesP = [[], []];
    this.comboFlash = { count: 0, time: 0, playerId: 0 };

    this.freezeTimer = 0.0;
    this.frenzyTimer = 0.0;
    this.bossHitFlash = 0.0;

    this.shakeTimer = 0.0;
    this.shakeIntensity = 0.0;
    this.shakeOffsetX = 0;
    this.shakeOffsetY = 0;

    this.stunTimes = [0, 0, 0, 0];
    this.popups = [];
    this.prevTips = [null, null, null, null];
  }

  shakeScreen(intensity, duration) {
    this.shakeIntensity = Math.max(this.shakeIntensity, intensity);
    this.shakeTimer = Math.max(this.shakeTimer, duration);
  }

  spawnPopup(pos, text, color, scale = 1.0) {
    const size = Math.floor(28 * scale);
    this.popups.push(new FloatingText(
      pos.x,
      pos.y,
      text,
      color,
      Math.random() * 80 - 40,
      Math.random() * -40 - 80,
      0.9,
      size
    ));
  }

  awardScore(points, playerId) {
    if (this.gameMode === "versus") {
      if ([0, 1].includes(playerId)) {
        this.scoreP1 = Math.max(0, this.scoreP1 + points);
      } else {
        this.scoreP2 = Math.max(0, this.scoreP2 + points);
      }
    } else {
      this.score = Math.max(0, this.score + points);
    }
  }

  maybeSpawn() {
    const now = performance.now() / 1000;

    // 보스가 화면에 살아있다면 스폰 대기
    const isBossActive = this.fruits.some(f => ["giant_watermelon", "giant_banana", "giant_apple"].includes(f.kind.name) && !f.sliced);
    if (isBossActive) {
      this.nextSpawn = now + 1.5;
      this.frenzyNextSpawn = now + 1.5;
      return;
    }

    // 피버 타임(Frenzy) 스폰 로직
    if (this.frenzyTimer > 0) {
      if (now < this.frenzyNextSpawn) return;

      const side = Math.random() < 0.5 ? "left" : "right";
      let kind = FruitKinds[Object.keys(FruitKinds)[Math.floor(Math.random() * 5)]]; // 일반 과일들

      if (Math.random() < 0.12) {
        kind = FruitKinds.golden_apple;
      } else if (this.gameMode === "coop" && Math.random() < 0.06) {
        kind = FruitKinds.hourglass;
      }

      const gravity = 1200.0;
      const flightTime = Math.random() * 0.4 + 1.3;

      let x, y, targetX, targetY;
      if (side === "left") {
        x = -40;
        y = Math.random() * (this.screenH * 0.4) + this.screenH * 0.3;
        targetX = Math.random() * (this.screenW * 0.45) + this.screenW * 0.4;
        targetY = Math.random() * (this.screenH * 0.3) + 80;
      } else {
        x = this.screenW + 40;
        y = Math.random() * (this.screenH * 0.4) + this.screenH * 0.3;
        targetX = Math.random() * (this.screenW * 0.45) + this.screenW * 0.15;
        targetY = Math.random() * (this.screenH * 0.3) + 80;
      }

      const vx = (targetX - x) / flightTime;
      const vy = (targetY - y - 0.5 * gravity * flightTime * flightTime) / flightTime;

      this.fruits.push(new Fruit(x, y, vx, vy, kind));
      this.frenzyNextSpawn = now + Math.random() * 0.14 + 0.18;
      return;
    }

    // 일반 모드 스폰 로직
    if (now < this.nextSpawn) return;

    const elapsed = this.ROUND_DURATION - this.gameTimer;
    const rateLow = Math.max(0.35, 1.0 - elapsed * 0.02);
    const rateHigh = Math.max(0.6, 1.5 - elapsed * 0.025);

    const burstChance = Math.min(0.6, 0.2 + elapsed * 0.015);
    let n = 1;
    if (Math.random() < burstChance) {
      n = Math.random() < 0.85 ? 2 : 3;
    }

    const allowBomb = elapsed >= 3.0;

    for (let i = 0; i < n; i++) {
      let kind = null;
      if (this.gameMode === "coop" && Math.random() < 0.12) {
        kind = FruitKinds.hourglass;
      } else {
        if (allowBomb && Math.random() < 0.18) {
          kind = Math.random() < 0.3 ? FruitKinds.mega_bomb : FruitKinds.bomb;
        } else {
          if (Math.random() < 0.18) {
            const specialKeys = ["golden_apple", "ice_banana", "frenzy_orange", "giant_watermelon", "giant_banana", "giant_apple"];
            kind = FruitKinds[specialKeys[Math.floor(Math.random() * specialKeys.length)]];
          } else {
            const basicKeys = ["apple", "orange", "watermelon", "lemon", "pineapple"];
            kind = FruitKinds[basicKeys[Math.floor(Math.random() * basicKeys.length)]];
          }
        }
      }

      const x = Math.random() * (this.screenW * 0.76) + this.screenW * 0.12;
      const spawnY = this.screenH + 60;
      const targetX = Math.random() * (this.screenW * 0.7) + this.screenW * 0.15;
      const targetY = Math.random() * (this.screenH * 0.3) + 60;
      const flightTime = Math.random() * 0.4 + 1.2;
      const gravity = 1200.0;

      const vx = (targetX - x) / flightTime;
      const vy = (targetY - spawnY - 0.5 * gravity * flightTime * flightTime) / flightTime;

      const fruit = new Fruit(x, spawnY, vx, vy, kind);

      if (["giant_watermelon", "giant_banana", "giant_apple"].includes(kind.name)) {
        this.sounds.play("alarm");
        const bossName = kind.name === "giant_watermelon" ? "왕수박" : (kind.name === "giant_banana" ? "왕바나나" : "왕사과");
        this.spawnPopup({ x: this.screenW / 2, y: this.screenH / 2 - 100 }, `🚨 거대 ${bossName} 출현! 🚨`, "#ff3232", 1.8);
        this.shakeScreen(15.0, 0.4);
      }

      this.fruits.push(fruit);
    }

    this.nextSpawn = now + Math.random() * (rateHigh - rateLow) + rateLow;
  }

  sliceFruits(trail, fingertip, prevTip, playerId) {
    const segments = [...trail.segments()];
    if (prevTip && fingertip) {
      segments.push([prevTip, fingertip]);
    }
    if (segments.length === 0) return;

    let slicedNow = 0;
    let lastSliceAngle = 0;

    for (let fruit of this.fruits) {
      if (fruit.sliced) continue;

      for (let [p1, p2] of segments) {
        const dx = p2.x - p1.x;
        const dy = p2.y - p1.y;
        if (dx * dx + dy * dy < 12.25) continue; // 최소 베기 길이 (3.5px)

        if (lineIntersectsCircle(p1, p2, { x: fruit.x, y: fruit.y }, fruit.hitboxRadius())) {
          lastSliceAngle = Math.atan2(dy, dx);

          // 보스 몬스터 체력 깎기
          if (["giant_watermelon", "giant_banana", "giant_apple"].includes(fruit.kind.name) && fruit.hp > 1) {
            fruit.hp -= 1;
            this.particles.spawnSparkSplash({ x: fruit.x, y: fruit.y }, fruit.kind.color, 15);
            this.shakeScreen(10.0, 0.15);
            this.spawnPopup({ x: fruit.x, y: fruit.y }, "HIT!", "#ff5050", 1.2);
            this.sounds.play("hit");
            this.bossHitFlash = 0.10;
            fruit.y = Math.max(180.0, fruit.y - 3.0); // 약간 튕겨올라감
          } else {
            this.onSlice(fruit, lastSliceAngle, playerId);
            slicedNow++;
          }
          break; // 다음 과일
        }
      }
    }

    if (slicedNow >= 2) {
      this.comboFlash = { count: slicedNow, time: performance.now() / 1000, playerId };
    }
  }

  onSlice(fruit, sliceAngle, playerId) {
    fruit.sliced = true;
    const pColor = [0, 1].includes(playerId) ? "#ff3c3c" : "#3cdcf5";
    this.shakeScreen(6.0, 0.1);

    // 폭탄 충돌
    if (fruit.isBomb() || fruit.kind.name === "mega_bomb") {
      const isMega = fruit.kind.name === "mega_bomb";
      const penalty = isMega ? -15 : -5;

      this.particles.spawnSplash({ x: fruit.x, y: fruit.y }, "#ff5a14", isMega ? 50 : 25);
      this.particles.spawnSparkSplash({ x: fruit.x, y: fruit.y }, "#ffe632", isMega ? 40 : 20);

      this.shakeScreen(isMega ? 26.0 : 14.0, isMega ? 0.45 : 0.25);
      this.awardScore(penalty, playerId);
      this.spawnPopup({ x: fruit.x, y: fruit.y }, `${penalty} 감점!`, "#ff3232", isMega ? 1.4 : 1.0);

      if (isMega) {
        this.sounds.play("mega_bomb");
        // 화면 클리어 기믹
        this.fruits.forEach(f => {
          if (!f.sliced && f !== fruit) {
            f.sliced = true;
            if (!f.isBomb() && f.kind.name !== "mega_bomb") {
              this.halves.push(new FruitHalf(f.x, f.y, f.vx * 0.6, f.vy * 0.6, f.kind, Math.random() * Math.PI, 1));
              this.halves.push(new FruitHalf(f.x, f.y, f.vx * 0.6, f.vy * 0.6, f.kind, Math.random() * Math.PI, -1));
            }
          }
        });
        this.spawnPopup({ x: this.screenW / 2, y: this.screenH / 2 - 50 }, "보드 클리어!", "#ff3232", 1.6);
      } else {
        this.sounds.play("bomb");
      }

      if (this.gameMode === "versus") {
        this.stunTimes[playerId] = (performance.now() / 1000) + (isMega ? 2.5 : 1.5);
      }

      // 쪼개지는 조각 연출
      this.halves.push(new FruitHalf(fruit.x, fruit.y, fruit.vx * 0.6, fruit.vy * 0.6, fruit.kind, sliceAngle, 1));
      this.halves.push(new FruitHalf(fruit.x, fruit.y, fruit.vx * 0.6, fruit.vy * 0.6, fruit.kind, sliceAngle, -1));
      return;
    }

    // 일반 과일 쪼개짐
    this.halves.push(new FruitHalf(fruit.x, fruit.y, fruit.vx * 0.6, fruit.vy * 0.6, fruit.kind, sliceAngle, 1));
    this.halves.push(new FruitHalf(fruit.x, fruit.y, fruit.vx * 0.6, fruit.vy * 0.6, fruit.kind, sliceAngle, -1));

    this.particles.spawnSplash({ x: fruit.x, y: fruit.y }, fruit.kind.juice, 24);
    this.particles.spawnSparkSplash({ x: fruit.x, y: fruit.y }, pColor, 12);

    let points = 1;

    if (fruit.kind.name === "golden_apple") {
      points = this.gameMode !== "versus" ? 10 : 5;
      this.particles.spawnSplash({ x: fruit.x, y: fruit.y }, "#ffd700", 30);
      this.spawnPopup({ x: fruit.x, y: fruit.y }, `+${points} 황금!`, "#ffd700", 1.4);
      this.sounds.play("special");
    } 
    else if (fruit.kind.name === "ice_banana") {
      points = 2;
      this.freezeTimer = 5.0;
      this.particles.spawnSplash({ x: fruit.x, y: fruit.y }, "#a0f0ff", 25);
      this.spawnPopup({ x: fruit.x, y: fruit.y }, "시간 정지!", "#64dcff", 1.4);
      this.sounds.play("special");
    } 
    else if (fruit.kind.name === "frenzy_orange") {
      points = 2;
      this.frenzyTimer = 5.0;
      this.spawnPopup({ x: fruit.x, y: fruit.y }, "피버 타임!", "#ff7d00", 1.4);
      this.sounds.play("special");
    } 
    else if (["giant_watermelon", "giant_banana", "giant_apple"].includes(fruit.kind.name)) {
      points = this.gameMode !== "versus" ? 50 : 30;
      this.particles.spawnSplash({ x: fruit.x, y: fruit.y }, fruit.kind.juice, 60);
      this.particles.spawnSparkSplash({ x: fruit.x, y: fruit.y }, fruit.kind.color, 40);
      const bossName = fruit.kind.name === "giant_watermelon" ? "왕수박" : (fruit.kind.name === "giant_banana" ? "왕바나나" : "왕사과");
      this.spawnPopup({ x: fruit.x, y: fruit.y }, `${bossName} 처치! +${points}`, "#3ce63c", 1.6);
      this.sounds.play("mega_bomb");
      this.shakeScreen(25.0, 0.45);
    } 
    else if (fruit.kind.name === "hourglass") {
      points = 0;
      if (this.gameMode === "coop") {
        this.gameTimer = Math.min(this.ROUND_DURATION, this.gameTimer + 5.0);
        this.particles.spawnSplash({ x: fruit.x, y: fruit.y }, "#c896ff", 20);
        this.spawnPopup({ x: fruit.x, y: fruit.y }, "+5초 연장!", "#c864ff", 1.4);
        this.sounds.play("special");
      }
    } 
    else {
      // 일반 과일 콤보 판정
      const now = performance.now() / 1000;
      const pIdx = [0, 1].includes(playerId) ? 0 : 1;
      let sliceTimes = this.gameMode === "versus" ? this.sliceTimesP[pIdx] : this.sliceTimesShared;

      sliceTimes = sliceTimes.filter(t => now - t <= this.COMBO_WINDOW);
      sliceTimes.push(now);

      if (this.gameMode === "versus") {
        this.sliceTimesP[pIdx] = sliceTimes;
      } else {
        this.sliceTimesShared = sliceTimes;
      }

      if (sliceTimes.length >= 3) {
        points += 5;
        this.comboFlash = { count: sliceTimes.length, time: now, playerId: pIdx };
        this.spawnPopup({ x: fruit.x, y: fruit.y }, `콤보 x${sliceTimes.length}! +5`, "#ffd250", 1.3);
        this.sounds.play("combo");
      } else {
        this.spawnPopup({ x: fruit.x, y: fruit.y }, `+${points}`, "#ffffff");
        this.sounds.play("slice");
      }
    }

    this.awardScore(points, playerId);
  }

  update(dt, fingertipsNorm) {
    const fingertipsPx = [null, null, null, null];
    const now = performance.now() / 1000;

    // 미디어파이프 검출 좌표를 1280x720 픽셀 좌표로 변환
    for (let i = 0; i < Math.min(4, fingertipsNorm.length); i++) {
      const fn = fingertipsNorm[i];
      if (!fn) continue;

      fingertipsPx[i] = { x: fn.x * this.screenW, y: fn.y * this.screenH };

      // versus 모드에서 기절상태인 경우 트레일 그리기만 하고 슬라이스 처리 안 함
      if (this.gameMode === "versus" && now < this.stunTimes[i]) {
        this.trails[i].add(fingertipsPx[i]);
        continue;
      }
      this.trails[i].add(fingertipsPx[i]);
    }

    this.trails.forEach(t => t.prune());

    // 화면 진동 업데이트
    if (this.shakeTimer > 0) {
      this.shakeTimer -= dt;
      this.shakeOffsetX = Math.floor(Math.random() * (this.shakeIntensity * 2) - this.shakeIntensity);
      this.shakeOffsetY = Math.floor(Math.random() * (this.shakeIntensity * 2) - this.shakeIntensity);
      this.shakeIntensity = Math.max(0.0, this.shakeIntensity - 40.0 * dt);
      if (this.shakeTimer <= 0) {
        this.shakeIntensity = 0.0;
        this.shakeOffsetX = 0;
        this.shakeOffsetY = 0;
      }
    } else {
      this.shakeOffsetX = 0;
      this.shakeOffsetY = 0;
    }

    // 시간 정지 버프 타이머
    if (this.freezeTimer > 0) {
      this.freezeTimer = Math.max(0.0, this.freezeTimer - dt);
    }
    if (this.frenzyTimer > 0) {
      this.frenzyTimer = Math.max(0.0, this.frenzyTimer - dt);
    }
    if (this.bossHitFlash > 0) {
      this.bossHitFlash = Math.max(0.0, this.bossHitFlash - dt);
    }

    const dtPhysics = this.freezeTimer > 0 ? dt * 0.3 : dt;

    // 팝업 안내 업데이트
    this.popups.forEach(p => p.update(dt));
    this.popups = this.popups.filter(p => p.life > 0);

    // 카운트다운
    if (this.state === "COUNTDOWN") {
      this.countdownTimer -= dt;
      const currentSec = Math.ceil(this.countdownTimer);
      if (currentSec > 0 && currentSec !== this.countdownLastSeconds) {
        this.sounds.play("tick");
        this.countdownLastSeconds = currentSec;
      }

      if (this.countdownTimer <= 0.0) {
        this.sounds.play("start");
        this.state = "PLAYING";
        this.gameTimer = this.ROUND_DURATION;
        this.nextSpawn = now + 0.5;
        this.spawnPopup({ x: this.screenW / 2, y: this.screenH / 2 }, "START!", "#32ff32", 2.5);
      }
    } 
    else if (this.state === "GAME_OVER") {
      // 게임 오버 상태일 때 '다시 하기' 버튼 터치 검사
      for (let i = 0; i < 4; i++) {
        if (!fingertipsPx[i]) continue;
        const segments = [...this.trails[i].segments()];
        if (this.prevTips[i]) {
          segments.push([this.prevTips[i], fingertipsPx[i]]);
        }
        if (segments.length === 0) continue;

        for (let btn of this.gameOverButtons) {
          for (let [p1, p2] of segments) {
            if (lineIntersectsCircle(p1, p2, { x: btn.x, y: btn.y }, btn.r)) {
              this.shakeScreen(12.0, 0.25);
              this.particles.spawnSparkSplash({ x: btn.x, y: btn.y }, btn.color, 30);
              this.particles.spawnSplash({ x: btn.x, y: btn.y }, btn.color, 20);
              this.sounds.play("special");
              if (btn.mode === "restart") {
                this.reset(this.gameMode);
              }
              break;
            }
          }
        }
      }
    } 
    else if (this.state === "PLAYING") {
      const timerDt = this.freezeTimer > 0 ? dt * 0.3 : dt;
      this.gameTimer = Math.max(0.0, this.gameTimer - timerDt);

      if (this.gameTimer <= 0.0) {
        this.state = "GAME_OVER";
        if (this.gameMode === "versus") {
          this.highScore = Math.max(this.highScore, this.scoreP1, this.scoreP2);
        } else {
          this.highScore = Math.max(this.highScore, this.score);
        }
      } else {
        this.maybeSpawn();

        // 과일 움직임 업데이트
        this.fruits.forEach(f => f.update(dtPhysics, this.GRAVITY));

        // 베기 검출
        for (let i = 0; i < 4; i++) {
          if (!fingertipsPx[i]) continue;
          if (this.gameMode === "versus" && now < this.stunTimes[i]) continue;
          this.sliceFruits(this.trails[i], fingertipsPx[i], this.prevTips[i], i);
        }

        // 화면 이탈/잘린 과일 제거
        this.fruits = this.fruits.filter(f => !f.crossedFloor(this.screenH) && !f.offscreen(this.screenH) && !f.sliced);
      }
    }

    // 절반 쪼개진 과일들 업데이트
    this.halves.forEach(h => h.update(dtPhysics, this.GRAVITY));
    this.halves = this.halves.filter(h => !h.offscreen(this.screenH));

    // 파티클 업데이트
    this.particles.update(dtPhysics);

    this.prevTips = [...fingertipsPx];
  }

  draw() {
    const ctx = this.ctx;
    ctx.clearRect(0, 0, this.screenW, this.screenH);

    ctx.save();
    // 화면 진동 오프셋 적용
    ctx.translate(this.shakeOffsetX, this.shakeOffsetY);

    if (this.state === "START_MENU") {
      this.drawStartMenu(ctx);
    } else {
      // 게임 플레이 중 드로잉
      this.fruits.forEach(f => f.draw(ctx));
      this.halves.forEach(h => h.draw(ctx));
      this.particles.draw(ctx);

      // 손가락 칼날 잔상 그리기
      for (let i = 0; i < 4; i++) {
        const color = this.getTrailColor(i);
        this.trails[i].draw(ctx, color);
      }

      this.drawHUD(ctx);

      if (this.state === "COUNTDOWN") {
        this.drawCountdown(ctx);
      }

      if (this.state === "GAME_OVER") {
        this.drawGameOver(ctx);
      }
    }

    // 팝업 표시
    this.popups.forEach(p => p.draw(ctx));

    // 랜드마크 포인터 라벨 표시
    this.drawFingerLabels(ctx);

    // 필터 연출 (얼음 상태, 피버 타임, 보스 타격 화이트아웃)
    if (this.freezeTimer > 0) {
      ctx.fillStyle = "rgba(0, 140, 255, 0.15)";
      ctx.fillRect(0, 0, this.screenW, this.screenH);
    }
    if (this.frenzyTimer > 0) {
      ctx.fillStyle = "rgba(255, 100, 0, 0.12)";
      ctx.fillRect(0, 0, this.screenW, this.screenH);
    }
    if (this.bossHitFlash > 0) {
      ctx.fillStyle = `rgba(255, 255, 255, ${this.bossHitFlash / 0.10 * 0.4})`;
      ctx.fillRect(0, 0, this.screenW, this.screenH);
    }

    ctx.restore();
  }

  drawFingerLabels(ctx) {
    const now = performance.now() / 1000;
    for (let i = 0; i < 4; i++) {
      const tip = this.prevTips[i];
      if (!tip) continue;

      const isStunned = this.gameMode === "versus" && now < this.stunTimes[i];
      const color = this.getTrailColor(i);

      ctx.save();
      ctx.beginPath();
      ctx.arc(tip.x, tip.y, 8, 0, Math.PI * 2);
      ctx.fillStyle = "#ffffff";
      ctx.fill();

      ctx.beginPath();
      ctx.arc(tip.x, tip.y, 10, 0, Math.PI * 2);
      ctx.strokeStyle = color;
      ctx.lineWidth = 2;
      ctx.stroke();

      const label = i in [0, 1] ? "P1" : "P2";
      ctx.fillStyle = isStunned ? "#969696" : "#ffffff";
      ctx.font = "bold 15px Outfit, sans-serif";
      ctx.textAlign = "left";
      ctx.fillText(label, tip.x + 14, tip.y - 4);

      if (isStunned) {
        ctx.fillStyle = "#ff5050";
        ctx.font = "bold 13px Outfit, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText("기절!", tip.x, tip.y - 18);
      }
      ctx.restore();
    }
  }

  drawStartMenu(ctx) {
    // 타이틀 섀도우 & 텍스트
    ctx.save();
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    ctx.fillStyle = '#645000';
    ctx.font = 'bold 90px Outfit, sans-serif';
    ctx.fillText("프루트 닌자: 웹 에디션", this.screenW / 2 + 3, 123);

    ctx.fillStyle = '#ffd700';
    ctx.fillText("프루트 닌자: 웹 에디션", this.screenW / 2, 120);

    ctx.fillStyle = '#e6e6e6';
    ctx.font = 'bold 24px Outfit, sans-serif';
    ctx.fillText("원하는 플레이 모드를 검지 손가락으로 베어서 선택하세요!", this.screenW / 2, 200);

    // 버튼 그리기
    this.menuButtons.forEach(btn => {
      ctx.beginPath();
      ctx.arc(btn.x, btn.y, btn.r, 0, Math.PI * 2);
      ctx.strokeStyle = btn.color;
      ctx.lineWidth = 4;
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(btn.x, btn.y, btn.r - 4, 0, Math.PI * 2);
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 1;
      ctx.stroke();

      ctx.fillStyle = btn.color + "28"; // 16% 투명도
      ctx.beginPath();
      ctx.arc(btn.x, btn.y, btn.r, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 32px Outfit, sans-serif";
      ctx.fillText(btn.text, btn.x, btn.y - 12);

      ctx.fillStyle = "#dcdcdc";
      ctx.font = "bold 16px Outfit, sans-serif";
      ctx.fillText(btn.subtext, btn.x, btn.y + 24);
    });

    ctx.restore();
  }

  drawHUD(ctx) {
    ctx.save();
    ctx.textBaseline = 'top';

    if (this.gameMode === "versus") {
      ctx.fillStyle = "#ff6464";
      ctx.font = "bold 32px Outfit, sans-serif";
      ctx.textAlign = "left";
      ctx.fillText(`P1 점수: ${this.scoreP1}`, 28, 20);

      ctx.fillStyle = "#64c8ff";
      ctx.textAlign = "right";
      ctx.fillText(`P2 점수: ${this.scoreP2}`, this.screenW - 28, 20);
    } else {
      const modeLabel = this.gameMode === "coop" ? "협동 점수" : "점수";
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 32px Outfit, sans-serif";
      ctx.textAlign = "left";
      ctx.fillText(`${modeLabel}: ${this.score}`, 28, 20);
    }

    // 타이머 렌더링
    const t = this.gameTimer;
    const ratio = t / this.ROUND_DURATION;
    let timerColor = "#ffffff";
    if (ratio <= 0.2) timerColor = "#ff5a5a";
    else if (ratio <= 0.5) timerColor = "#ffdc50";

    ctx.fillStyle = timerColor;
    ctx.font = "bold 32px Outfit, sans-serif";

    if (this.gameMode === "versus") {
      ctx.textAlign = "center";
      ctx.fillText(`${t.toFixed(1)}초`, this.screenW / 2, 20);

      // 대결 모드 타임바
      const barW = 200, barH = 8, barX = this.screenW / 2 - barW / 2, barY = 66;
      ctx.fillStyle = "#3c3c3c";
      ctx.beginPath();
      ctx.roundRect(barX, barY, barW, barH, 4);
      ctx.fill();

      const fillW = barW * Math.max(0.0, Math.min(1.0, ratio));
      if (fillW > 0) {
        ctx.fillStyle = timerColor;
        ctx.beginPath();
        ctx.roundRect(barX, barY, fillW, barH, 4);
        ctx.fill();
      }
    } else {
      ctx.textAlign = "right";
      ctx.fillText(`${t.toFixed(1)}초`, this.screenW - 28, 20);

      // 일반 타임바
      const barW = 280, barH = 12, barX = this.screenW - 28 - barW, barY = 70;
      ctx.fillStyle = "#3c3c3c";
      ctx.beginPath();
      ctx.roundRect(barX, barY, barW, barH, 4);
      ctx.fill();

      const fillW = barW * Math.max(0.0, Math.min(1.0, ratio));
      if (fillW > 0) {
        ctx.fillStyle = timerColor;
        ctx.beginPath();
        ctx.roundRect(barX, barY, fillW, barH, 4);
        ctx.fill();
      }
    }

    // 콤보 팝업 렌더링
    const { count, time, playerId } = this.comboFlash;
    if (count >= 3) {
      const age = (performance.now() / 1000) - time;
      if (age < 1.2) {
        const alpha = Math.max(0.0, 1 - age / 1.2);
        ctx.globalAlpha = alpha;
        const playerLabel = this.gameMode === "versus" ? `P${playerId + 1} ` : "";
        const cColor = playerId === 0 && this.gameMode === "versus" ? "#ff6464" : (playerId === 1 && this.gameMode === "versus" ? "#64c8ff" : "#ffd250");
        ctx.fillStyle = cColor;
        ctx.font = "bold 60px Outfit, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText(`${playerLabel}콤보 x${count}!`, this.screenW / 2, 120);
      }
    }

    ctx.restore();
  }

  drawCountdown(ctx) {
    const val = Math.ceil(this.countdownTimer);
    if (val > 0) {
      const frac = this.countdownTimer - Math.floor(this.countdownTimer);
      const scale = 1.0 + frac * 0.5;

      ctx.save();
      // 카운트다운 백그라운드 원
      ctx.beginPath();
      ctx.arc(this.screenW / 2, this.screenH / 2, 85 * scale, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(0, 0, 0, 0.45)";
      ctx.fill();

      ctx.fillStyle = "#ffd250";
      ctx.font = `bold ${Math.floor(110 * scale)}px Outfit, sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(val.toString(), this.screenW / 2, this.screenH / 2);
      ctx.restore();
    }
  }

  drawGameOver(ctx) {
    ctx.save();
    ctx.fillStyle = "rgba(0, 0, 0, 0.75)";
    ctx.fillRect(0, 0, this.screenW, this.screenH);

    ctx.textAlign = "center";
    ctx.textBaseline = "middle";

    ctx.fillStyle = "#ffd250";
    ctx.font = "bold 70px Outfit, sans-serif";
    ctx.fillText("시간 종료!", this.screenW / 2, this.screenH / 2 - 170);

    if (this.gameMode === "versus") {
      let winText = "무승부!";
      let winColor = "#dcdcdc";
      if (this.scoreP1 > this.scoreP2) {
        winText = "플레이어 1 승리!";
        winColor = "#ff6464";
      } else if (this.scoreP2 > this.scoreP1) {
        winText = "플레이어 2 승리!";
        winColor = "#64c8ff";
      }

      ctx.fillStyle = winColor;
      ctx.font = "bold 56px Outfit, sans-serif";
      ctx.fillText(winText, this.screenW / 2, this.screenH / 2 - 80);

      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 32px Outfit, sans-serif";
      ctx.fillText(`P1: ${this.scoreP1}점  vs  P2: ${this.scoreP2}점`, this.screenW / 2, this.screenH / 2);
    } else {
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 42px Outfit, sans-serif";
      ctx.fillText(`최종 점수: ${this.score}`, this.screenW / 2, this.screenH / 2 - 60);

      if (this.highScore) {
        ctx.fillStyle = "#dcdcdc";
        ctx.font = "bold 24px Outfit, sans-serif";
        ctx.fillText(`최고 점수: ${this.highScore}`, this.screenW / 2, this.screenH / 2 - 10);
      }
    }

    // 다시 하기 버튼 렌더링
    this.gameOverButtons.forEach(btn => {
      ctx.beginPath();
      ctx.arc(btn.x, btn.y, btn.r, 0, Math.PI * 2);
      ctx.strokeStyle = btn.color;
      ctx.lineWidth = 4;
      ctx.stroke();

      ctx.fillStyle = btn.color + "28";
      ctx.beginPath();
      ctx.arc(btn.x, btn.y, btn.r, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 32px Outfit, sans-serif";
      ctx.fillText(btn.text, btn.x, btn.y - 12);

      ctx.fillStyle = "#dcdcdc";
      ctx.font = "bold 16px Outfit, sans-serif";
      ctx.fillText(btn.subtext, btn.x, btn.y + 24);
    });

    ctx.restore();
  }

  getTrailColor(idx) {
    const colors = [
      "#ff3c3c", // P1 오른손 (빨강)
      "#ff8c3c", // P1 왼손 (주황)
      "#3cdcf5", // P2 오른손 (하늘)
      "#3cffdc"  // P2 왼손 (청록)
    ];
    return colors[idx % colors.length];
  }
}

// ------------------------------------------
// 웹캠 연동 및 MediaPipe 설정 & 초기화
// ------------------------------------------
const videoElement = document.getElementById('webcam');
const loadingScreen = document.getElementById('loading-screen');
const statusMessage = document.getElementById('status-message');
const startBtn = document.getElementById('start-btn');

const game = new Game();
let lastTime = performance.now();
let activeFingertips = [null, null, null, null];

// 감지된 손가락 좌표들을 이전 프레임 슬롯에 할당하는 알고리즘 (Nearest Neighbor + EMA 스무딩)
function assignDetections(detections) {
  const numSlots = 4;
  const a = 0.28; // 스무딩 가중치
  
  const prev = [...activeFingertips];
  const nDet = detections.length;
  const assignedDet = new Array(nDet).fill(false);
  const assignedSlot = new Array(numSlots).fill(false);
  const pairs = []; // [slotIdx, detIdx]
  
  if (nDet === 0) {
    return [null, null, null, null];
  }
  
  // 1차 패스: 기존에 활성화된 슬롯에 대해 가장 가까운 감지 좌표 매칭
  const candidates = [];
  for (let si = 0; si < numSlots; si++) {
    if (prev[si] === null) continue;
    const sx = prev[si].x;
    const sy = prev[si].y;
    for (let di = 0; di < nDet; di++) {
      const dx = detections[di].x;
      const dy = detections[di].y;
      const distSq = (dx - sx) * (dx - sx) + (dy - sy) * (dy - sy);
      candidates.push({ distSq, si, di });
    }
  }
  
  candidates.sort((first, second) => first.distSq - second.distSq);
  
  for (let cand of candidates) {
    if (assignedSlot[cand.si] || assignedDet[cand.di]) continue;
    pairs.push([cand.si, cand.di]);
    assignedSlot[cand.si] = true;
    assignedDet[cand.di] = true;
  }
  
  // 2차 패스: 매칭되지 않은 새로운 감지 좌표를 남은 빈 슬롯에 임의 할당
  for (let di = 0; di < nDet; di++) {
    if (assignedDet[di]) continue;
    for (let si = 0; si < numSlots; si++) {
      if (!assignedSlot[si]) {
        pairs.push([si, di]);
        assignedSlot[si] = true;
        assignedDet[di] = true;
        break;
      }
    }
  }
  
  // EMA 스무딩 적용하여 신규 슬롯 배열 반환
  const newSlots = [null, null, null, null];
  for (let [si, di] of pairs) {
    const dx = detections[di].x;
    const dy = detections[di].y;
    const prevPos = prev[si];
    if (prevPos === null) {
      newSlots[si] = { x: dx, y: dy };
    } else {
      newSlots[si] = {
        x: a * dx + (1 - a) * prevPos.x,
        y: a * dy + (1 - a) * prevPos.y
      };
    }
  }
  
  return newSlots;
}

// MediaPipe Hands 결과 수집 콜백
function onResults(results) {
  const detections = [];

  if (results.multiHandLandmarks && results.multiHandedness) {
    const handsCount = results.multiHandLandmarks.length;

    for (let i = 0; i < handsCount; i++) {
      const landmarks = results.multiHandLandmarks[i];
      // 검지 끝 좌표 (8번)
      const tip = landmarks[8];
      
      // X좌표 거울반사 대칭(MediaPipe 입력이 좌우 반전되므로 1-x 적용)
      const rawX = 1.0 - tip.x;
      const rawY = tip.y;
      
      detections.push({ x: rawX, y: rawY });
    }
  }

  // 감지 결과를 슬롯에 지정하여 activeFingertips 고정
  activeFingertips = assignDetections(detections);
}

// MediaPipe 객체 초기화
const hands = new Hands({
  locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`
});

hands.setOptions({
  maxNumHands: 2,
  modelComplexity: 1,
  minDetectionConfidence: 0.55,
  minTrackingConfidence: 0.55
});
hands.onResults(onResults);

// 웹 브라우저 MediaDevices 카메라 연결
async function initCamera() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      video: {
        width: { ideal: 1280 },
        height: { ideal: 720 },
        facingMode: 'user'
      },
      audio: false
    });
    
    videoElement.srcObject = stream;
    
    // 비디오 데이터가 성공적으로 적재되면 MediaPipe 전송 루프 활성화
    videoElement.onloadedmetadata = () => {
      statusMessage.innerText = "손 추적 모듈(MediaPipe) 로딩 중...";
      
      let isTrackingReady = false;
      
      // 프레임 전송 루프 (비동기)
      async function sendFrame() {
        if (videoElement.paused || videoElement.ended) return;
        try {
          await hands.send({ image: videoElement });
          if (!isTrackingReady) {
            isTrackingReady = true;
            statusMessage.innerText = "플레이 준비 완료!";
            document.querySelector(".loader").style.display = "none";
            startBtn.style.display = "inline-block";
          }
        } catch (e) {
          console.error("MediaPipe 처리 오류:", e);
        }
        requestAnimationFrame(sendFrame);
      }
      
      videoElement.play();
      sendFrame();
    };
  } catch (err) {
    console.error("카메라 스트림 획득 실패:", err);
    statusMessage.innerHTML = "<span style='color:#ff5050'>카메라를 연결하거나 브라우저 카메라 접근 권한을 수락해 주세요.</span>";
    document.querySelector(".loader").style.display = "none";
  }
}

// 게임 업데이트 & 드로잉 메인 프레임 루프
function frameLoop(time) {
  const dt = Math.min(0.1, (time - lastTime) / 1000); // 프레임 드랍 보정 상한 0.1초
  lastTime = time;

  // 게임 시작 메뉴 상태일 때 손가락을 휘둘러 모드 버튼(원형)을 벨 시 선택
  if (game.state === "START_MENU") {
    // 궤적 업데이트
    for (let i = 0; i < 4; i++) {
      const tip = activeFingertips[i];
      if (tip) {
        const px = { x: tip.x * game.screenW, y: tip.y * game.screenH };
        game.trails[i].add(px);
      }
      game.trails[i].prune();
    }

    for (let i = 0; i < 4; i++) {
      const tip = activeFingertips[i];
      if (!tip) continue;
      const px = { x: tip.x * game.screenW, y: tip.y * game.screenH };
      const prev = game.prevTips[i];

      const segments = [...game.trails[i].segments()];
      if (prev) segments.push([prev, px]);

      for (let btn of game.menuButtons) {
        for (let [p1, p2] of segments) {
          if (lineIntersectsCircle(p1, p2, { x: btn.x, y: btn.y }, btn.r)) {
            // 해당 모드로 리셋 & 카운트다운 진입
            game.sounds.play("start");
            game.reset(btn.mode);
            break;
          }
        }
      }
    }

    game.prevTips = activeFingertips.map(tip => tip ? { x: tip.x * game.screenW, y: tip.y * game.screenH } : null);
  } else {
    // 일반 인게임 플레이 루프 작동
    game.update(dt, activeFingertips);
  }

  // 캔버스 드로잉
  game.draw();

  requestAnimationFrame(frameLoop);
}

// 메인 초기화 및 버튼 클릭 이벤트
startBtn.addEventListener('click', () => {
  // 브라우저 정책상 사용자 상호작용 후 오디오 활성화
  game.sounds.init();
  
  loadingScreen.classList.remove('active');
  game.state = "START_MENU";
});

// 키보드 입력 매니저 (R 키 재시작, ESC 키 시작화면)
window.addEventListener('keydown', (e) => {
  if (e.key === 'r' || e.key === 'R') {
    if (game.state === "GAME_OVER") {
      game.sounds.play("special");
      game.reset(game.gameMode);
    }
  } else if (e.key === 'Escape') {
    game.state = "START_MENU";
    game.fruits = [];
    game.halves = [];
    game.particles.particles = [];
  }
});

// 카메라 로드 시작
initCamera();
requestAnimationFrame(frameLoop);
