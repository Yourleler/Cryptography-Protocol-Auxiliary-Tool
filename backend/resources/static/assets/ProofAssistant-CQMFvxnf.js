import{_ as oe,u as ue,k as ie,A as re,o as c,c as p,a as l,d as a,w as r,f as z,i as N,n as I,t as _,F as q,m as O,l as S,p as n,r as o,h as y,y as k}from"./index-8Bt7c02g.js";const de={class:"page-container"},ce={class:"assistant-layout"},ve={class:"input-panel glass-card"},pe={class:"panel-header"},me={class:"action-row"},fe={class:"output-panel glass-card"},ge={class:"panel-header"},_e={key:0,class:"task-progress"},ye={class:"progress-steps"},ke={class:"progress-hint"},he={key:1,class:"output-content"},xe={key:2,class:"output-empty"},Ae={class:"empty-icon"},Ce={key:0,class:"rag-refs glass-card"},be={class:"ref-list"},we={key:1,class:"validation-result glass-card"},Ie={__name:"ProofAssistant",setup(Se){const U=ue(),C=n(""),v=n(""),u=n(""),H=n(""),R=n([]),h=n(!1),x=n(!1),m=n(null),B=n(null),M=n(!0),G=n([]),d=n(0),f=n(0),g=n("");let T=null,D=null;const A=["正在提交任务...","正在检索相关案例...","正在调用大语言模型生成证明...","模型正在思考中，请耐心等待...","即将完成，正在整理输出结果..."];function W(){d.value=1,f.value=5,g.value=A[0];let t=0;D=setInterval(()=>{t+=500,t<2e3?(d.value=1,f.value=Math.min(15,5+t/200),g.value=A[0]):t<6e3?(d.value=2,f.value=Math.min(40,15+(t-2e3)/200),g.value=A[1]):t<3e4?(d.value=3,f.value=Math.min(85,40+(t-6e3)/600),g.value=t<15e3?A[2]:A[3]):(f.value=Math.min(95,85+(t-3e4)/3e3),g.value=A[4])},500)}function $(){D&&(clearInterval(D),D=null)}function P(){T&&(clearInterval(T),T=null),$()}const F=[`请证明ElGamal加密方案在DDH假设下满足IND-CPA安全性。

方案描述：
- 密钥生成：选择素数阶群G，生成元g，随机选择x，计算h=g^x，公钥pk=(G,g,h)，私钥sk=x
- 加密：对消息m∈G，随机选择r，计算c1=g^r, c2=m·h^r
- 解密：计算m=c2/c1^x

请给出完整的规约证明，将IND-CPA攻击者规约到DDH判定问题。`,`请证明Schnorr签名方案在离散对数假设下，在随机预言机模型中满足EUF-CMA安全性。

方案描述：
- 密钥生成：选择素数阶群G，生成元g，随机选择x，计算y=g^x
- 签名：随机选择k，计算r=g^k，e=H(m||r)，s=k-xe mod q
- 验证：计算r'=g^s·y^e，检查e=H(m||r')

使用Forking Lemma给出安全性证明。`,`请证明在UC（通用可组合）框架下，基于理想功能F_OT构造的1-out-of-2不经意传输协议的安全性。

协议描述：
- 发送方持有输入(m0, m1)
- 接收方持有选择位b
- 协议结束后接收方获得m_b，发送方不知道b

请构造模拟器S，证明真实世界与理想世界的不可区分性。`,`请证明Pedersen承诺方案满足计算隐藏性和完美绑定性（在离散对数假设下）。

方案描述：
- 公共参数：素数阶群G，生成元g,h（其中log_g(h)未知）
- 承诺：对消息m，随机选择r，计算C=g^m·h^r
- 打开：公开(m,r)，验证C=g^m·h^r

分别证明隐藏性和绑定性。`,`请证明基于LWE（Learning With Errors）假设的Regev公钥加密方案满足IND-CPA安全性。

方案描述：
- 参数：n维格，模数q，误差分布χ
- 密钥生成：随机选择矩阵A，秘密向量s，误差e，公钥(A, b=As+e)
- 加密：选择随机向量r，计算密文(c1=A^T·r, c2=b^T·r+⌊q/2⌋·m)

将语义安全性规约到LWE判定问题。`,`请证明Diffie-Hellman密钥交换协议在CDH假设下的安全性，并分析其在中间人攻击下的脆弱性。

协议描述：
- Alice选择随机数a，发送A=g^a
- Bob选择随机数b，发送B=g^b
- 共享密钥K=g^{ab}

证明被动攻击者无法计算共享密钥，并讨论主动攻击场景。`,`请分析RSA-OAEP填充方案在随机预言机模型下的IND-CCA2安全性证明。

说明：
- RSA函数：f(x)=x^e mod N
- OAEP填充使用两个哈希函数G和H
- 加密：对消息m，选择随机r，计算s=m⊕G(r), t=r⊕H(s)，密文c=f(s||t)

给出从CCA2攻击者到RSA单向性的规约。`,`请证明基于配对的BLS签名方案在CDH假设下（在随机预言机模型中）满足EUF-CMA安全性。

方案描述：
- 密钥生成：随机选择x，公钥pk=g^x（g为G2的生成元）
- 签名：σ=H(m)^x（H映射到G1）
- 验证：检查e(σ,g)=e(H(m),pk)

利用配对性质构造规约证明。`];function K(){const t=Math.floor(Math.random()*F.length);C.value=F[t],v.value="",u.value="",m.value=null,k.success("已填充随机示例")}async function j(){try{const t=await S.prompts.getPublicList({page:1,page_size:50});t.code===200&&(R.value=t.data.list)}catch{}}function J(t){if(t){const e=R.value.find(i=>i.id===t);e&&k.info(`已选择模板: ${e.name}`)}}async function Q(){if(!U.isLoggedIn){k.warning("请先登录");return}P(),h.value=!0,u.value="processing",v.value="",m.value=null,G.value=[];try{const t=await S.proofs.generate({input_text:C.value,template_id:H.value||void 0,use_rag:M.value});t.code===200?(B.value=t.data.id,W(),T=setInterval(()=>X(t.data.id),2e3)):(u.value="failed",v.value=t.message||"提交失败",h.value=!1)}catch{u.value="failed",v.value="提交失败，请稍后重试",h.value=!1}}async function X(t){try{const e=await S.proofs.getTaskStatus("generate",t);if(e.code===200){const i=e.data;i.status==="completed"?(P(),f.value=100,g.value="生成完成！",setTimeout(()=>{v.value=i.output_text,u.value="completed",G.value=i.rag_refs||[],h.value=!1},400)):i.status==="failed"&&(P(),v.value=i.output_text||"生成失败",u.value="failed",h.value=!1)}}catch{}}async function Y(){if(!U.isLoggedIn){k.warning("请先登录");return}x.value=!0,m.value=null;try{const t=await S.proofs.validate({input_proof:v.value,generation_id:B.value});if(t.code===200){const e=t.data.id,i=setInterval(async()=>{try{const b=await S.proofs.getTaskStatus("validate",e);if(b.code===200){const w=b.data;(w.result!=="pass"||w.issues_found)&&(clearInterval(i),m.value=w,x.value=!1,k.success("校验完成"))}}catch{}},2e3);setTimeout(()=>{clearInterval(i),x.value&&(x.value=!1,k.warning("校验超时"))},12e4)}}catch{x.value=!1,k.error("校验提交失败")}}return ie(j),re(P),(t,e)=>{const i=o("el-option"),b=o("el-select"),w=o("el-input"),Z=o("MagicStick"),V=o("el-icon"),E=o("el-button"),ee=o("CircleCheck"),te=o("Refresh"),le=o("el-switch"),L=o("el-tag"),ae=o("el-progress"),se=o("Document"),ne=o("router-link");return c(),p("div",de,[e[14]||(e[14]=l("div",{class:"page-header"},[l("h1",{class:"section-title"},"证明辅助生成"),l("p",{class:"section-subtitle"},"上传非形式化的密码学逻辑描述，获取模型输出的证明步骤")],-1)),l("div",ce,[l("div",ve,[l("div",pe,[e[3]||(e[3]=l("h3",null,"输入区域",-1)),a(b,{modelValue:H.value,"onUpdate:modelValue":e[0]||(e[0]=s=>H.value=s),placeholder:"选择提示词模板(可选)",clearable:"",style:{width:"240px"},onChange:J},{default:r(()=>[(c(!0),p(q,null,O(R.value,s=>(c(),z(i,{key:s.id,label:s.name,value:s.id},null,8,["label","value"]))),128))]),_:1},8,["modelValue"])]),a(w,{modelValue:C.value,"onUpdate:modelValue":e[1]||(e[1]=s=>C.value=s),type:"textarea",rows:10,placeholder:"请输入密码学方案/协议的非形式化描述..."},null,8,["modelValue"]),l("div",me,[a(E,{type:"primary",loading:h.value,onClick:Q,disabled:!C.value.trim()},{default:r(()=>[a(V,null,{default:r(()=>[a(Z)]),_:1}),e[4]||(e[4]=y(" 生成证明 ",-1))]),_:1},8,["loading","disabled"]),a(E,{loading:x.value,onClick:Y,disabled:!v.value.trim()},{default:r(()=>[a(V,null,{default:r(()=>[a(ee)]),_:1}),e[5]||(e[5]=y(" 逻辑校验 ",-1))]),_:1},8,["loading","disabled"]),a(E,{onClick:K,type:"info",plain:""},{default:r(()=>[a(V,null,{default:r(()=>[a(te)]),_:1}),e[6]||(e[6]=y(" 随机示例 ",-1))]),_:1}),a(le,{modelValue:M.value,"onUpdate:modelValue":e[2]||(e[2]=s=>M.value=s),"active-text":"RAG增强","inactive-text":"",style:{"margin-left":"auto"}},null,8,["modelValue"])])]),l("div",fe,[l("div",ge,[e[7]||(e[7]=l("h3",null,"输出区域",-1)),u.value?(c(),z(L,{key:0,type:u.value==="completed"?"success":u.value==="failed"?"danger":"warning",size:"small"},{default:r(()=>[y(_(u.value==="completed"?"生成完成":u.value==="failed"?"生成失败":"生成中..."),1)]),_:1},8,["type"])):N("",!0)]),u.value==="processing"?(c(),p("div",_e,[l("div",ye,[l("div",{class:I(["step",{active:d.value>=1,done:d.value>1}])},[...e[8]||(e[8]=[l("div",{class:"step-dot"},null,-1),l("span",null,"提交任务",-1)])],2),l("div",{class:I(["step-line",{active:d.value>=2}])},null,2),l("div",{class:I(["step",{active:d.value>=2,done:d.value>2}])},[...e[9]||(e[9]=[l("div",{class:"step-dot"},null,-1),l("span",null,"RAG检索",-1)])],2),l("div",{class:I(["step-line",{active:d.value>=3}])},null,2),l("div",{class:I(["step",{active:d.value>=3}])},[...e[10]||(e[10]=[l("div",{class:"step-dot"},null,-1),l("span",null,"模型生成",-1)])],2)]),a(ae,{percentage:f.value,"stroke-width":6,"show-text":!1,color:"var(--primary-color)",style:{"margin-top":"20px"}},null,8,["percentage"]),l("p",ke,_(g.value),1)])):v.value?(c(),p("div",he,[l("pre",null,_(v.value),1)])):(c(),p("div",xe,[l("div",Ae,[a(V,{size:48,color:"var(--text-muted)"},{default:r(()=>[a(se)]),_:1})]),e[11]||(e[11]=l("p",null,"证明结果将在此处显示",-1))]))])]),G.value.length>0?(c(),p("div",Ce,[e[12]||(e[12]=l("h3",null,"RAG参考案例",-1)),l("div",be,[(c(!0),p(q,null,O(G.value,s=>(c(),p("div",{class:"ref-item",key:s.id},[a(ne,{to:`/cases/${s.id}`,class:"ref-title"},{default:r(()=>[y(_(s.title),1)]),_:2},1032,["to"]),a(L,{size:"small",type:"info",style:{"margin-left":"8px"}},{default:r(()=>[y("相似度 "+_((s.score*100).toFixed(1))+"%",1)]),_:2},1024)]))),128))])])):N("",!0),m.value?(c(),p("div",we,[e[13]||(e[13]=l("h3",null,"逻辑校验结果",-1)),a(L,{type:m.value.result==="pass"?"success":"warning",style:{"margin-bottom":"12px"}},{default:r(()=>[y(_(m.value.result==="pass"?"逻辑通过":"发现问题"),1)]),_:1},8,["type"]),l("pre",null,_(m.value.issues_found),1)])):N("",!0)])}}},Te=oe(Ie,[["__scopeId","data-v-3e22493c"]]);export{Te as default};
