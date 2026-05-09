import React, { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from 'recharts'
import { Send, Bot, User, Zap, BarChart2, MessageSquare, ChevronDown, ChevronUp, Loader } from 'lucide-react'

const API = 'http://localhost:8000'
const COLORS = ['#6366f1','#22d3ee','#f59e0b','#10b981','#f43f5e','#a855f7','#fb923c']

const QUICK_QUESTIONS = [
  "Which titles performed best in 2025?",
  "Why is Stellar Run trending recently?",
  "Compare Dark Orbit vs Last Kingdom",
  "Which city had the strongest engagement last month?",
  "What explains weak comedy performance?",
  "What recommendations would you give leadership?"
]

export default function App() {
  const [messages, setMessages] = useState([{
    role: 'assistant',
    content: "Hello! I'm your AI Insights Assistant. Ask me anything about movie performance, audience trends, or business strategy. I'll pull data from our SQL database, internal reports, and spreadsheets.",
    tool_trace: []
  }])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [tab, setTab] = useState('chat')
  const [analytics, setAnalytics] = useState(null)
  const [analyticsLoading, setAnalyticsLoading] = useState(false)
  const messagesEndRef = useRef(null)

  useEffect(() => { messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages])

  const sendMessage = async (text) => {
    const userMsg = text || input.trim()
    if (!userMsg || loading) return
    setInput('')
    const newMessages = [...messages, { role: 'user', content: userMsg }]
    setMessages(newMessages)
    setLoading(true)
    try {
      const payload = newMessages
        .filter(m => m.role !== 'system')
        .map(m => ({ role: m.role, content: m.content }))
      const res = await axios.post(`${API}/api/chat/`, { messages: payload })
      setMessages(prev => [...prev, { role: 'assistant', content: res.data.response, tool_trace: res.data.tool_trace }])
    } catch (e) {
      setMessages(prev => [...prev, { role: 'assistant', content: `Error: ${e.response?.data?.detail || e.message}`, tool_trace: [] }])
    }
    setLoading(false)
  }

  const loadAnalytics = async () => {
    setAnalyticsLoading(true)
    try {
      const [top, genre, regional] = await Promise.all([
        axios.get(`${API}/api/analytics/top-movies?year=2025&limit=8`),
        axios.get(`${API}/api/analytics/genre-performance`),
        axios.get(`${API}/api/analytics/regional-engagement?limit=8`)
      ])
      setAnalytics({ top: top.data.rows, genre: genre.data.rows, regional: regional.data.rows })
    } catch (e) { console.error(e) }
    setAnalyticsLoading(false)
  }

  useEffect(() => { if (tab === 'analytics') loadAnalytics() }, [tab])

  return (
    <div style={styles.app}>
      <header style={styles.header}>
        <div style={styles.headerInner}>
          <div style={{ display:'flex', alignItems:'center', gap:10 }}>
            <div style={styles.logo}><Zap size={20} color="#6366f1"/></div>
            <span style={styles.brandName}>AI Insights Assistant</span>
            <span style={styles.badge}>Entertainment Co.</span>
          </div>
          <div style={styles.tabs}>
            {[['chat','Chat',<MessageSquare size={15}/>],['analytics','Analytics',<BarChart2 size={15}/>]].map(([id,label,icon]) => (
              <button key={id} onClick={()=>setTab(id)} style={{...styles.tabBtn, ...(tab===id?styles.tabActive:{})}}>
                {icon}{label}
              </button>
            ))}
          </div>
        </div>
      </header>

      {tab === 'chat' ? (
        <div style={styles.chatLayout}>
          <aside style={styles.sidebar}>
            <p style={styles.sidebarTitle}>Quick Questions</p>
            {QUICK_QUESTIONS.map((q,i) => (
              <button key={i} style={styles.quickBtn} onClick={()=>sendMessage(q)}>{q}</button>
            ))}
            <div style={styles.divider}/>
            <p style={styles.sidebarTitle}>Data Sources</p>
            {['SQL Database','PDF Reports','CSV Files'].map(s=>(
              <div key={s} style={styles.sourceTag}><span style={styles.dot}/>  {s}</div>
            ))}
          </aside>

          <main style={styles.chatMain}>
            <div style={styles.messages}>
              {messages.map((m,i) => <MessageBubble key={i} msg={m}/>)}
              {loading && <div style={styles.loadingBubble}><Loader size={16} style={{animation:'spin 1s linear infinite'}}/> Analyzing across data sources...</div>}
              <div ref={messagesEndRef}/>
            </div>
            <div style={styles.inputArea}>
              <input
                style={styles.input}
                value={input}
                onChange={e=>setInput(e.target.value)}
                onKeyDown={e=>e.key==='Enter'&&!e.shiftKey&&sendMessage()}
                placeholder="Ask a business question..."
                disabled={loading}
              />
              <button style={styles.sendBtn} onClick={()=>sendMessage()} disabled={loading||!input.trim()}>
                <Send size={18}/>
              </button>
            </div>
          </main>
        </div>
      ) : (
        <AnalyticsView analytics={analytics} loading={analyticsLoading}/>
      )}
    </div>
  )
}

function MessageBubble({ msg }) {
  const [showTrace, setShowTrace] = useState(false)
  const isUser = msg.role === 'user'
  return (
    <div style={{...styles.bubble, ...(isUser?styles.userBubble:styles.aiBubble)}}>
      <div style={styles.bubbleHeader}>
        {isUser ? <User size={14}/> : <Bot size={14}/>}
        <span>{isUser?'You':'Assistant'}</span>
      </div>
      <p style={styles.bubbleText}>{msg.content}</p>
      {msg.tool_trace?.length > 0 && (
        <div>
          <button style={styles.traceToggle} onClick={()=>setShowTrace(!showTrace)}>
            {showTrace?<ChevronUp size={12}/>:<ChevronDown size={12}/>}
            {msg.tool_trace.length} tool{msg.tool_trace.length>1?'s':''} used
          </button>
          {showTrace && msg.tool_trace.map((t,i)=>(
            <div key={i} style={styles.traceItem}>
              <span style={styles.toolBadge}>{t.tool}</span>
              <code style={styles.traceCode}>{JSON.stringify(t.input,null,2)}</code>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function AnalyticsView({ analytics, loading }) {
  if (loading) return <div style={styles.centered}><Loader size={32} style={{animation:'spin 1s linear infinite'}}/></div>
  if (!analytics) return <div style={styles.centered}>Loading analytics...</div>
  return (
    <div style={styles.analyticsGrid}>
      <ChartCard title="Top Movies by Views (2025)">
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={analytics.top.slice(0,8).map(r=>({name:r.title?.substring(0,12),views:r.total_views}))}>
            <XAxis dataKey="name" tick={{fill:'#94a3b8',fontSize:11}} angle={-30} textAnchor="end" height={55}/>
            <YAxis tick={{fill:'#94a3b8',fontSize:11}}/>
            <Tooltip contentStyle={{background:'#1e2235',border:'1px solid #3d4466',color:'#e2e8f0'}}/>
            <Bar dataKey="views" fill="#6366f1" radius={[4,4,0,0]}/>
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>

      <ChartCard title="Views by Genre">
        <ResponsiveContainer width="100%" height={280}>
          <PieChart>
            <Pie data={analytics.genre.map(r=>({name:r.genre,value:r.total_views}))} cx="50%" cy="50%" outerRadius={100} dataKey="value" label={({name,percent})=>`${name} ${(percent*100).toFixed(0)}%`}>
              {analytics.genre.map((_,i)=><Cell key={i} fill={COLORS[i%COLORS.length]}/>)}
            </Pie>
            <Tooltip contentStyle={{background:'#1e2235',border:'1px solid #3d4466',color:'#e2e8f0'}}/>
          </PieChart>
        </ResponsiveContainer>
      </ChartCard>

      <ChartCard title="Regional Engagement Score">
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={analytics.regional.map(r=>({name:r.city,score:parseFloat(r.avg_engagement).toFixed(2)}))}>
            <XAxis dataKey="name" tick={{fill:'#94a3b8',fontSize:11}} angle={-30} textAnchor="end" height={55}/>
            <YAxis tick={{fill:'#94a3b8',fontSize:11}} domain={[0,10]}/>
            <Tooltip contentStyle={{background:'#1e2235',border:'1px solid #3d4466',color:'#e2e8f0'}}/>
            <Bar dataKey="score" fill="#22d3ee" radius={[4,4,0,0]}/>
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>

      <ChartCard title="Avg Completion Rate by Genre">
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={analytics.genre.map(r=>({name:r.genre,rate:parseFloat(r.avg_completion||0).toFixed(2)}))}>
            <XAxis dataKey="name" tick={{fill:'#94a3b8',fontSize:11}}/>
            <YAxis tick={{fill:'#94a3b8',fontSize:11}} domain={[0,1]}/>
            <Tooltip contentStyle={{background:'#1e2235',border:'1px solid #3d4466',color:'#e2e8f0'}}/>
            <Bar dataKey="rate" fill="#10b981" radius={[4,4,0,0]}/>
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>
    </div>
  )
}

function ChartCard({ title, children }) {
  return (
    <div style={styles.chartCard}>
      <h3 style={styles.chartTitle}>{title}</h3>
      {children}
    </div>
  )
}

const styles = {
  app:{minHeight:'100vh',display:'flex',flexDirection:'column',background:'#0f1117'},
  header:{background:'#1a1d27',borderBottom:'1px solid #2d3148',padding:'0 24px'},
  headerInner:{maxWidth:1400,margin:'0 auto',height:58,display:'flex',alignItems:'center',justifyContent:'space-between'},
  logo:{width:36,height:36,borderRadius:8,background:'#1e2235',display:'flex',alignItems:'center',justifyContent:'center',border:'1px solid #3d4466'},
  brandName:{fontWeight:700,fontSize:17,color:'#e2e8f0'},
  badge:{background:'#1e2235',border:'1px solid #3d4466',borderRadius:20,padding:'2px 10px',fontSize:11,color:'#94a3b8'},
  tabs:{display:'flex',gap:4},
  tabBtn:{display:'flex',alignItems:'center',gap:6,padding:'6px 14px',borderRadius:8,border:'none',cursor:'pointer',background:'transparent',color:'#94a3b8',fontSize:13,fontWeight:500},
  tabActive:{background:'#1e2235',color:'#6366f1',border:'1px solid #3d4466'},
  chatLayout:{display:'flex',flex:1,maxWidth:1400,margin:'0 auto',width:'100%',gap:0,padding:'20px 24px',gap:16},
  sidebar:{width:220,flexShrink:0,display:'flex',flexDirection:'column',gap:6},
  sidebarTitle:{fontSize:11,fontWeight:700,color:'#64748b',textTransform:'uppercase',letterSpacing:1,margin:'8px 0 4px'},
  quickBtn:{background:'#1a1d27',border:'1px solid #2d3148',borderRadius:8,padding:'8px 10px',color:'#cbd5e1',fontSize:12,cursor:'pointer',textAlign:'left',lineHeight:1.4,transition:'border-color 0.2s'},
  divider:{height:1,background:'#2d3148',margin:'8px 0'},
  sourceTag:{display:'flex',alignItems:'center',gap:8,fontSize:12,color:'#64748b',padding:'4px 0'},
  dot:{width:6,height:6,borderRadius:'50%',background:'#10b981',flexShrink:0},
  chatMain:{flex:1,display:'flex',flexDirection:'column',background:'#1a1d27',borderRadius:12,border:'1px solid #2d3148',overflow:'hidden'},
  messages:{flex:1,overflowY:'auto',padding:20,display:'flex',flexDirection:'column',gap:12,minHeight:0,maxHeight:'calc(100vh - 200px)'},
  bubble:{borderRadius:12,padding:'12px 16px',maxWidth:'88%'},
  userBubble:{alignSelf:'flex-end',background:'#1e2a4a',border:'1px solid #2d4a8a'},
  aiBubble:{alignSelf:'flex-start',background:'#1e2235',border:'1px solid #2d3148'},
  bubbleHeader:{display:'flex',alignItems:'center',gap:6,marginBottom:6,color:'#64748b',fontSize:12},
  bubbleText:{color:'#e2e8f0',fontSize:14,lineHeight:1.7,whiteSpace:'pre-wrap'},
  traceToggle:{display:'flex',alignItems:'center',gap:4,marginTop:10,background:'none',border:'1px solid #3d4466',borderRadius:6,padding:'3px 8px',color:'#6366f1',fontSize:11,cursor:'pointer'},
  traceItem:{marginTop:6,background:'#0f1117',borderRadius:8,padding:10},
  toolBadge:{fontSize:11,background:'#1e2a4a',color:'#818cf8',padding:'2px 8px',borderRadius:20,fontWeight:600},
  traceCode:{display:'block',marginTop:6,fontSize:11,color:'#64748b',whiteSpace:'pre-wrap',fontFamily:'monospace'},
  loadingBubble:{display:'flex',alignItems:'center',gap:8,color:'#64748b',fontSize:13,padding:'8px 0'},
  inputArea:{padding:'12px 16px',borderTop:'1px solid #2d3148',display:'flex',gap:10},
  input:{flex:1,background:'#0f1117',border:'1px solid #2d3148',borderRadius:8,padding:'10px 14px',color:'#e2e8f0',fontSize:14,outline:'none'},
  sendBtn:{background:'#6366f1',border:'none',borderRadius:8,padding:'10px 14px',cursor:'pointer',color:'white',display:'flex',alignItems:'center'},
  analyticsGrid:{display:'grid',gridTemplateColumns:'repeat(2,1fr)',gap:16,padding:24,maxWidth:1400,margin:'0 auto',width:'100%'},
  chartCard:{background:'#1a1d27',borderRadius:12,border:'1px solid #2d3148',padding:'20px'},
  chartTitle:{fontSize:14,fontWeight:600,color:'#94a3b8',marginBottom:16},
  centered:{display:'flex',justifyContent:'center',alignItems:'center',flex:1,color:'#64748b',gap:12}
}