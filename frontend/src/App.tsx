import { useEffect, useMemo, useState } from 'react'

type PermissionLevel = 'runtime' | 'special' | 'normal'
type Permission = { name: string; category: string; title: string; description: string; known: boolean; level?: PermissionLevel }
type Tracker = { name: string; categories: string[]; url: string }
type Analysis = { id: string; fileName: string; appName: string; packageName: string; permissions: Permission[]; trackers?: Tracker[] | null; source: 'mobsf' | 'demo' }
type Comparison = { common: string[]; leftOnly: string[]; rightOnly: string[] }
const API_BASE = window.location.protocol === 'chrome-extension:' ? 'http://127.0.0.1:8001' : ''
const apiFetch = (path: string, options?: RequestInit) => fetch(`${API_BASE}${path}`, options)

const demoPermission = (name: string, category: string, title: string, description: string, level: PermissionLevel = 'runtime'): Permission => ({
  name: `android.permission.${name}`, category, title, description, known: true, level,
})
const demo: [Analysis, Analysis] = [
  {
    id: 'demo-photo', fileName: 'sample-camera.apk', appName: '사진 메모 (가상 예시)', packageName: 'example.photo', source: 'demo', trackers: [],
    permissions: [
      demoPermission('CAMERA', '카메라', '카메라 사용', '허용하면 앱에서 카메라로 사진이나 영상을 찍을 수 있어요.'),
      demoPermission('READ_MEDIA_IMAGES', '사진·미디어', '사진 읽기', '허용하면 기기에 저장된 사진을 볼 수 있어요.'),
      demoPermission('INTERNET', '네트워크', '인터넷 연결', '앱이 인터넷에 연결할 수 있어요. 이 권한만으로 내 정보를 보냈는지는 알 수 없어요.', 'normal'),
    ],
  },
  {
    id: 'demo-map', fileName: 'sample-map.apk', appName: '동네 지도 (가상 예시)', packageName: 'example.map', source: 'demo',
    trackers: [{ name: '예시 광고 도구 (가상)', categories: ['광고', '사용자 식별'], url: '' }],
    permissions: [
      demoPermission('ACCESS_FINE_LOCATION', '위치', '정확한 위치', '허용하면 앱이 내 현재 위치를 자세히 알 수 있어요. 실제 정확도는 기기 설정에 따라 달라져요.'),
      demoPermission('ACCESS_BACKGROUND_LOCATION', '위치', '백그라운드 위치', '허용하면 앱을 열어두지 않은 동안에도 내 위치에 접근할 수 있어요.'),
      demoPermission('INTERNET', '네트워크', '인터넷 연결', '앱이 인터넷에 연결할 수 있어요. 이 권한만으로 내 정보를 보냈는지는 알 수 없어요.', 'normal'),
    ],
  },
]

const categorySymbol: Record<string, string> = {
  '카메라': '◎', '마이크': '◉', '위치': '⌖', '연락처': '♧', '사진·미디어': '▧', '네트워크': '↗',
  '메시지': '▤', '통화': '◌', '일정': '▦', '기기 정보': '▣', '알림': '◈',
  '저장공간': '▥', '신체·활동': '♡', '주변 기기': '⌁', '계정': '◍', '보안·인증': '⚿',
  '앱 동작': '↻', '설치된 앱': '▦', '광고·추적': '⇄', '결제': '₩',
}

// How Android grants each kind of permission, in plain words.
const levelLabel: Record<PermissionLevel, string> = {
  runtime: '사용 중 허락 필요',
  special: '설정에서 직접 허용',
  normal: '설치 시 자동 허용',
}

// One sentence per tracker category (labels come from backend/app/trackers.py).
const trackerCategoryText: Record<string, string> = {
  '광고': '광고를 보여 주거나 광고 효과를 재는 도구예요.',
  '사용 통계': '앱을 어떻게 쓰는지 통계를 내는 도구예요.',
  '오류 보고': '앱이 멈추거나 오류가 나면 그 기록을 개발사에 보내기 위한 도구예요.',
  '사용자 식별': '여러 앱이나 기기에서 같은 사용자를 알아보는 데 쓰일 수 있어요.',
  '위치 활용': '위치 정보를 활용하는 기능이 들어 있는 도구예요.',
  '성향 분석': '사용 패턴으로 관심사를 분석하는 데 쓰일 수 있어요.',
}

function describeTracker(categories: string[]) {
  const sentences = [...new Set(categories.map(category => trackerCategoryText[category]).filter(Boolean))]
  return sentences.length ? sentences.join(' ') : '외부 회사가 만든 도구예요. 어떤 용도인지는 분류되지 않았어요.'
}

function TrackerList({ trackers }: { trackers?: Tracker[] | null }) {
  if (trackers == null) return <p className="feedback tracker-section">이 분석 결과에는 외부 추적 도구 정보가 없어요.</p>
  return <section className="tracker-section">
    <h4 className="tracker-heading"><span className="symbol">⇄</span>외부 회사 도구<span className="count">{trackers.length}</span></h4>
    {trackers.length === 0
      ? <p className="feedback">MobSF가 알고 있는 추적 도구는 찾지 못했어요. 목록에 없는 도구가 들어 있을 수는 있어요.</p>
      : <div className="permission-list">{trackers.map(tracker => <article className="permission tracker" key={tracker.name}>
        <div className="permission-top"><strong>{tracker.name}</strong></div>
        <p>{describeTracker(tracker.categories)}</p>
        {tracker.categories.length > 0 && <div className="chips">{tracker.categories.map(category => <span className="compare-chip" key={category}>{category}</span>)}</div>}
        {tracker.url && <a className="tracker-link" href={tracker.url} target="_blank" rel="noreferrer">자세히 보기 ↗</a>}
      </article>)}</div>}
    <p className="tracker-note">앱 안에 이 도구의 코드가 들어 있다는 뜻이에요. 실제로 작동하는지, 어떤 정보를 보내는지는 이 분석으로 알 수 없어요.</p>
  </section>
}

function PermissionList({ permissions }: { permissions: Permission[] }) {
  const grouped = useMemo(() => permissions.reduce<Record<string, Permission[]>>((groups, permission) => {
    (groups[permission.category] ??= []).push(permission)
    return groups
  }, {}), [permissions])
  if (!permissions.length) return <p className="feedback">MobSF 결과에 선언된 권한이 없습니다.</p>
  return <div className="permission-groups">
    {Object.entries(grouped).map(([category, items]) => <section className="permission-group" key={category}>
      <h4><span className="symbol">{categorySymbol[category] ?? '◇'}</span>{category}<span className="count">{items?.length}</span></h4>
      <div className="permission-list">{items?.map(permission => <article className="permission" key={permission.name}>
        <div className="permission-top"><strong>{permission.title}</strong>{permission.level && <span className={`level level-${permission.level}`}>{levelLabel[permission.level]}</span>}{!permission.known && <span className="unknown">설명 미등록</span>}</div>
        <p>{permission.description}</p>
        <code>{permission.name}</code>
      </article>)}</div>
    </section>)}
  </div>
}

function App() {
  const [analyses, setAnalyses] = useState<[Analysis | null, Analysis | null]>([null, null])
  const [busy, setBusy] = useState<number | null>(null)
  const [error, setError] = useState('')
  const [comparison, setComparison] = useState<Comparison | null>(null)
  const [serverStatus, setServerStatus] = useState<'checking' | 'ready' | 'unconfigured' | 'offline'>('checking')

  useEffect(() => {
    apiFetch('/api/health').then(async response => {
      if (!response.ok) throw new Error('offline')
      return response.json() as Promise<{ mobsfConfigured: boolean }>
    }).then(health => setServerStatus(health.mobsfConfigured ? 'ready' : 'unconfigured'))
      .catch(() => setServerStatus('offline'))
  }, [])

  useEffect(() => {
    if (!analyses[0] || !analyses[1]) { setComparison(null); return }
    if (analyses[0].source === 'demo' && analyses[1].source === 'demo') {
      const leftNames = new Set(analyses[0].permissions.map(permission => permission.name))
      const rightNames = new Set(analyses[1].permissions.map(permission => permission.name))
      setComparison({
        common: [...leftNames].filter(name => rightNames.has(name)).sort(),
        leftOnly: [...leftNames].filter(name => !rightNames.has(name)).sort(),
        rightOnly: [...rightNames].filter(name => !leftNames.has(name)).sort(),
      })
      return
    }
    const controller = new AbortController()
    apiFetch('/api/compare', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: controller.signal,
      body: JSON.stringify({ left: analyses[0], right: analyses[1] }),
    }).then(async response => {
      if (!response.ok) throw new Error('비교 결과를 불러오지 못했습니다.')
      return response.json() as Promise<Comparison>
    }).then(setComparison).catch(err => { if (err.name !== 'AbortError') setError(err.message) })
    return () => controller.abort()
  }, [analyses])

  async function analyze(file: File, slot: number) {
    setError('')
    setBusy(slot)
    const form = new FormData()
    form.append('file', file)
    try {
      const response = await apiFetch('/api/analyze', { method: 'POST', body: form })
      const result = await response.json()
      if (!response.ok) throw new Error(result.detail || '분석에 실패했습니다.')
      setAnalyses(previous => { const next = [...previous] as [Analysis | null, Analysis | null]; next[slot] = result as Analysis; return next })
    } catch (err) {
      setError(err instanceof Error ? err.message : '분석에 실패했습니다.')
    } finally { setBusy(null) }
  }

  const [left, right] = analyses
  const byName = new Map([...(left?.permissions ?? []), ...(right?.permissions ?? [])].map(permission => [permission.name, permission]))
  const listNames = (names: string[]) => names.length ? names.map(name => <span className="compare-chip" key={name}>{byName.get(name)?.title ?? name}</span>) : <span className="none">없음</span>

  return <div className="page">
    <header className="site-header"><div className="shell header-inner"><a className="brand" href="#top"><span className="brand-mark">◈</span> DataMirror</a><span className="header-caption">Android 권한을 더 명확하게</span></div></header>
    <main id="top" className="shell">
      <section className="hero"><div className="eyebrow">MOBILE WEB <span> / </span> ANDROID 앱 권한 통역</div>
        <h1>이 앱은 내 정보에<br /><em>어디까지 접근할 수 있을까?</em></h1>
        <p>APK를 올리면 MobSF가 권한과 외부 추적 도구를 찾아요. DataMirror가 그 의미를 쉬운 말로 풀어드립니다.</p>
        <div className="hero-rule"><span>정적 분석 기반</span><span>쉬운 한국어 설명</span><span>추적 도구 통역</span><span>앱 간 비교</span></div>
      </section>

      <section className="notice" role="note"><span className="notice-icon">i</span><div><strong>이 화면은 접근 가능성을 보여줍니다.</strong><p>권한 선언만으로 실제 허용 여부나 개인정보의 접근·수집·전송 여부를 확인할 수 없습니다. 앱 기능에 꼭 필요한 권한인지도 자동 판정하지 않습니다.</p></div></section>

      <p className="server-status" role="status">{serverStatus === 'ready' ? '● MobSF 분석 준비 완료' : serverStatus === 'unconfigured' ? '● 서버 연결됨 · MobSF API 키 설정 필요' : serverStatus === 'offline' ? '● 로컬 분석 서버 연결 안 됨 · 가상 예시는 사용 가능' : '● 로컬 분석 서버 확인 중'}</p>

      <section className="workspace" aria-labelledby="workspace-heading"><div className="section-heading"><div><span className="section-kicker">01 / 분석하기</span><h2 id="workspace-heading">비교할 APK를 올려주세요</h2></div><button className="text-button" onClick={() => { setError(''); setAnalyses(demo) }}>가상 예시 보기 <span aria-hidden="true">↗</span></button></div>
        <div className="upload-grid">{[0, 1].map(slot => <div className="upload-card" key={slot}>
          <div className="upload-label"><span>APP {slot === 0 ? 'A' : 'B'}</span><span className="slot-number">0{slot + 1}</span></div>
          {analyses[slot] ? <div className="loaded"><div className="loaded-icon">▣</div><strong>{analyses[slot]?.appName}</strong><small>{analyses[slot]?.fileName}</small><span className="loaded-meta">{analyses[slot]?.permissions.length}개 권한{analyses[slot]?.trackers ? ` · 외부 도구 ${analyses[slot]?.trackers?.length}개` : ''} · {analyses[slot]?.source === 'demo' ? '가상 예시' : 'MobSF 분석'}</span></div> : <div className="empty-upload"><div className="upload-arrow">↑</div><strong>APK 파일 선택</strong><span>Android 앱 패키지 · 최대 50MB</span></div>}
          <label className="upload-action">{busy === slot ? '분석 중…' : analyses[slot] ? '다른 APK로 교체' : '파일 찾아보기'}<input type="file" accept=".apk,application/vnd.android.package-archive" disabled={busy !== null} onChange={event => { const file = event.target.files?.[0]; if (file) void analyze(file, slot); event.target.value = '' }} /></label>
        </div>)}</div>
        {busy !== null && <p className="feedback" role="status">MobSF에서 APK를 분석하고 있습니다. 파일 크기에 따라 시간이 걸릴 수 있습니다.</p>}
        {error && <p className="error" role="alert">{error}</p>}
      </section>

      {(left || right) && <section className="results" aria-labelledby="results-heading"><div className="section-heading"><div><span className="section-kicker">02 / 결과 읽기</span><h2 id="results-heading">권한을 쉽게 살펴보세요</h2></div></div>
        <div className="level-legend">{(Object.keys(levelLabel) as PermissionLevel[]).map(level => <span key={level}><span className={`level level-${level}`}>{levelLabel[level]}</span>{level === 'runtime' ? '앱이 쓰기 전에 허락을 물어요' : level === 'special' ? '설정 화면에서 직접 켜야 해요' : '설치만 하면 따로 묻지 않아요'}</span>)}</div>
        <div className="result-grid">{analyses.map((analysis, index) => <div className="result-panel" key={index}>
          {analysis ? <><div className="result-title"><div><span>APP {index === 0 ? 'A' : 'B'}</span><h3>{analysis.appName}</h3><small>{analysis.packageName || analysis.fileName}</small></div><strong>{analysis.permissions.length}<small>개 권한</small></strong></div><PermissionList permissions={analysis.permissions} /><TrackerList trackers={analysis.trackers} /></> : <div className="result-placeholder">APP {index === 0 ? 'A' : 'B'}를 추가하면 권한을 볼 수 있습니다.</div>}
        </div>)}</div>
      </section>}

      {left && right && <section className="comparison" aria-labelledby="comparison-heading"><div className="section-heading"><div><span className="section-kicker">03 / 차이 비교</span><h2 id="comparison-heading">두 앱의 권한 차이</h2></div></div>
        {comparison ? <div className="compare-grid"><div className="compare-column"><span className="compare-index">01</span><h3>두 앱 모두</h3><p>공통으로 선언한 권한</p><div className="chips">{listNames(comparison.common)}</div></div><div className="compare-column"><span className="compare-index">02</span><h3>APP A에만</h3><p>{left.appName}</p><div className="chips">{listNames(comparison.leftOnly)}</div></div><div className="compare-column"><span className="compare-index">03</span><h3>APP B에만</h3><p>{right.appName}</p><div className="chips">{listNames(comparison.rightOnly)}</div></div></div> : <p className="feedback">비교 결과를 불러오는 중입니다.</p>}
      </section>}
    </main>
    <footer className="footer"><div className="shell footer-inner"><strong>DataMirror</strong><span>권한 선언을 이해하는 첫 단계 · 실제 데이터 사용 여부는 별도 검증이 필요합니다.</span></div></footer>
  </div>
}

export default App
