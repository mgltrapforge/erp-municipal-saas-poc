var tabs = {};
var schemas = {
  "people": ["name","cpf","email","phone","type"],
  "laws": ["code","title","description"],
  "cost-centers": ["code","name"],
  "products": ["code","name","unit"],
  "taxes": ["code","name","rate"],
  "lgpd-terms": ["title","version","content","active"],
  "data-inventory": ["area","data_type","legal_basis","retention"],
  "certificates": ["alias","owner","status"],
  "workflow": ["name","bpmn_xml","status"],
  "budget": ["title","date","ppa_link","loa_link","notes"],
  "hr": ["person_name","position","salary","esocial_status"],
  "health": ["patient_name","professional","voice_note","framingham_score","sus_billing_type"],
  "education": ["student_name","class_name","attendance","assessment"],
  "tax-assessment": ["taxpayer_name","tax_type","base_value","calculated_value","dec_status"]
};

var labels = {
  name:"Nome", cpf:"CPF", email:"E-mail", phone:"Telefone", type:"Tipo",
  code:"Código", title:"Título", description:"Descrição", rate:"Alíquota",
  unit:"Unidade", version:"Versão", content:"Conteúdo", active:"Ativo",
  area:"Área", data_type:"Tipo de dado", legal_basis:"Base legal", retention:"Retenção",
  alias:"Apelido", owner:"Proprietário", status:"Status",
  bpmn_xml:"BPMN XML", date:"Data", ppa_link:"Vínculo PPA", loa_link:"Vínculo LOA", notes:"Observações",
  person_name:"Pessoa", position:"Cargo", salary:"Salário", esocial_status:"eSocial",
  patient_name:"Paciente", professional:"Profissional", voice_note:"Comando/nota de voz", framingham_score:"Escore Framingham", sus_billing_type:"Faturamento SUS",
  student_name:"Aluno", class_name:"Turma", attendance:"Frequência %", assessment:"Avaliação",
  taxpayer_name:"Contribuinte", tax_type:"Tributo", base_value:"Base de cálculo", calculated_value:"Valor calculado", dec_status:"Domicílio eletrônico"
};

function api(path, opts){
  opts = opts || {};
  opts.headers = opts.headers || {};
  if(opts.body && !opts.raw){ opts.headers["Content-Type"] = "application/json"; }
  return fetch(path, opts).then(function(r){ return r.json(); });
}

function openTab(id, title){
  tabs[id] = title;
  renderTabs(id);
  if(id === "home") return renderHome();
  if(id === "audit") return renderLogs("audit", "Auditoria de dados");
  if(id === "access") return renderLogs("access", "Logs de acesso");
  if(id === "documents") return renderDocuments();
  return renderCrud(id, title);
}

function renderTabs(active){
  var el = document.getElementById("tabs");
  el.innerHTML = "";
  for(var id in tabs){
    var t = document.createElement("span");
    t.className = "tab" + (id === active ? " active" : "");
    t.innerHTML = tabs[id] + " ×";
    t.onclick = (function(tabId){ return function(){ openTab(tabId, tabs[tabId]); }; })(id);
    el.appendChild(t);
  }
}

function renderHome(){
  var w = document.getElementById("workspace");
  w.innerHTML = "<h2>Painel Executivo</h2><div id='summary' class='cards'></div><h3>Checklist POC</h3><pre id='checklist'></pre>";
  api("/api/summary").then(function(data){
    var s = document.getElementById("summary");
    s.innerHTML = "";
    for(var k in data){
      s.innerHTML += "<div class='card'><span>"+k+"</span><strong>"+data[k]+"</strong></div>";
    }
    document.getElementById("checklist").textContent =
      "Infraestrutura SaaS: aplicativo web em camadas e pronto para cloud\n" +
      "Segurança: login, sessão, logs, auditoria, transações ORM e HTTPS via proxy\n" +
      "LGPD: termos, consentimentos e inventário\n" +
      "ERP Global: cadastro único, GED, workflow, exportações\n" +
      "Módulos POC: orçamento, RH, saúde, educação e arrecadação\n" +
      "Observação: Tier II, SSL real e integrações oficiais dependem do ambiente de produção";
  });
}

function renderCrud(module, title){
  var fields = schemas[module] || [];
  var html = "<h2>"+title+"</h2><div class='toolbar'>" +
    "<button onclick=\"loadModule('"+module+"')\">Atualizar</button>" +
    "<a class='button' href='/api/export/"+module+"/csv'>Exportar CSV</a>" +
    "<a class='button' href='/api/export/"+module+"/pdf'>Exportar PDF</a></div>";
  html += "<form id='form-"+module+"' onsubmit=\"saveItem(event,'"+module+"')\"><div class='form-grid'>";
  for(var i=0;i<fields.length;i++){
    var f = fields[i];
    if(f.indexOf("content")>=0 || f.indexOf("description")>=0 || f.indexOf("notes")>=0 || f.indexOf("assessment")>=0 || f.indexOf("bpmn")>=0 || f.indexOf("voice")>=0){
      html += "<label>"+(labels[f]||f)+"<textarea name='"+f+"'></textarea></label>";
    } else {
      html += "<label>"+(labels[f]||f)+"<input name='"+f+"'></label>";
    }
  }
  html += "</div><button type='submit'>Salvar novo registro</button></form><div id='list-"+module+"' class='table-wrap'></div>";
  document.getElementById("workspace").innerHTML = html;
  loadModule(module);
}

function saveItem(ev, module){
  ev.preventDefault();
  var form = document.getElementById("form-"+module);
  var data = {};
  var fields = schemas[module] || [];
  for(var i=0;i<fields.length;i++){
    data[fields[i]] = form.elements[fields[i]].value;
  }
  api("/api/"+module, {method:"POST", body:JSON.stringify(data)}).then(function(){
    form.reset();
    loadModule(module);
  });
}

function loadModule(module){
  api("/api/"+module).then(function(rows){
    renderTable("list-"+module, rows, module);
  });
}

function renderTable(target, rows, module){
  var el = document.getElementById(target);
  if(!rows || !rows.length){ el.innerHTML = "<p>Nenhum registro encontrado.</p>"; return; }
  var headers = [];
  for(var k in rows[0]) headers.push(k);
  var html = "<table><thead><tr>";
  for(var i=0;i<headers.length;i++) html += "<th>"+headers[i]+"</th>";
  html += "<th>Ações</th></tr></thead><tbody>";
  for(var r=0;r<rows.length;r++){
    html += "<tr>";
    for(var h=0;h<headers.length;h++) html += "<td>"+escapeHtml(rows[r][headers[h]])+"</td>";
    html += "<td><button onclick=\"deleteItem('"+module+"',"+rows[r].id+")\">Excluir</button></td></tr>";
  }
  html += "</tbody></table>";
  el.innerHTML = html;
}

function deleteItem(module, id){
  if(!confirm("Excluir registro?")) return;
  api("/api/"+module+"/"+id, {method:"DELETE"}).then(function(){ loadModule(module); });
}

function renderLogs(kind, title){
  document.getElementById("workspace").innerHTML = "<h2>"+title+"</h2><div id='log-list' class='table-wrap'></div>";
  api("/api/"+kind).then(function(rows){ renderTable("log-list", rows, kind); });
}

function renderDocuments(){
  var html = "<h2>GED - Gestão Eletrônica de Documentos</h2>" +
    "<p>Upload com versionamento, metadados, OCR opcional e exportação.</p>" +
    "<form id='upload-form' onsubmit='uploadDoc(event)' enctype='multipart/form-data'>" +
    "<div class='form-grid'><label>Título<input name='title'></label><label>Arquivo<input type='file' name='file' required></label></div>" +
    "<button>Enviar documento</button></form><div class='toolbar'><button onclick=\"loadModule('documents')\">Atualizar</button>" +
    "<a class='button' href='/api/export/documents/csv'>Exportar CSV</a><a class='button' href='/api/export/documents/pdf'>Exportar PDF</a></div><div id='list-documents' class='table-wrap'></div>";
  document.getElementById("workspace").innerHTML = html;
  loadModule("documents");
}

function uploadDoc(ev){
  ev.preventDefault();
  var form = document.getElementById("upload-form");
  var fd = new FormData(form);
  fetch("/api/upload", {method:"POST", body:fd}).then(function(r){return r.json();}).then(function(){
    form.reset();
    loadModule("documents");
  });
}

function escapeHtml(value){
  if(value === null || value === undefined) return "";
  return String(value).replace(/[&<>"']/g,function(m){return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#039;"}[m];});
}

openTab("home", "Painel");
