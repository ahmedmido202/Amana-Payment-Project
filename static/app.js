const form = document.getElementById('transfer');
const errorBox = document.getElementById('error');
const statusNames = {1:'ناجحة',2:'فاشلة',3:'قيد الانتظار',4:'ملغاة'};
const currencies = {1:'EGP',2:'USD',3:'EUR'};
const banks = {1:'CIB',2:'بنك مصر',3:'البنك الأهلي المصري',4:'QNB الأهلي'};
const wallets = {1:'فودافون كاش',2:'أورنج كاش',3:'e& كاش',4:'محفظة بنكية'};
function updateRails() {
  const type = Number(form.elements.type_id.value);
  document.getElementById('bank-field').hidden = type === 2;
  document.getElementById('wallet-field').hidden = type === 1;
}
document.getElementById('type').addEventListener('change', updateRails);
updateRails();
function showError(message) { errorBox.textContent = message; errorBox.hidden = false; }
function addRow(container, label, value) {
  const row = document.createElement('div'); row.className = 'row';
  const key = document.createElement('span'); key.textContent = label;
  const text = document.createElement('span'); text.textContent = value;
  row.append(key,text); container.append(row);
}
function renderReceipt(result) {
  const tx = result.transaction;
  const receipt = document.getElementById('receipt'); receipt.replaceChildren();
  document.getElementById('receipt-state').textContent = statusNames[tx.status_id] || tx.status_id;
  const amount = document.createElement('div'); amount.className = 'value'; amount.textContent = tx.amount;
  const currency = document.createElement('div'); currency.className = 'currency'; currency.textContent = currencies[tx.currency_id];
  const details = document.createElement('div'); details.className = 'details';
  addRow(details,'المرسل',tx.sender_name); addRow(details,'المستلم',tx.receiver_name);
  addRow(details,'رقم المستلم التجريبي',tx.receiver_phone);
  if(tx.bank_id) addRow(details,'البنك',banks[tx.bank_id]);
  if(tx.wallet_id) addRow(details,'المحفظة',wallets[tx.wallet_id]);
  addRow(details,'رقم المعاملة',tx.transaction_id); addRow(details,'الرقم المرجعي',tx.reference_number);
  addRow(details,'التوقيت',new Date(tx.transaction_timestamp).toLocaleString('ar-EG'));
  const delivery = document.createElement('p'); delivery.className = 'success-note';
  delivery.textContent = result.delivery === 'sent' ? 'تم إرسال الحدث التجريبي. لا توجد حركة أموال حقيقية.' : 'تمت المحاكاة فقط. لا توجد حركة أموال حقيقية.';
  receipt.append(amount,currency,details,delivery);
}
let busy = false;
async function send(url, payload) {
  if(busy) return;
  busy = true; errorBox.hidden = true;
  document.querySelectorAll('button').forEach(button => button.disabled = true);
  try {
    const options = {method:'POST'};
    if(payload) { options.headers = {'Content-Type':'application/json'}; options.body = JSON.stringify(payload); }
    const response = await fetch(url,options);
    const result = await response.json();
    if(!response.ok) {
      if(response.status === 422) throw new Error('راجع بيانات النموذج. ' + (Array.isArray(result.detail) ? result.detail.map(item => item.loc.slice(1).join('.') + ': ' + item.msg).join(' — ') : String(result.detail)));
      throw new Error('تعذر إرسال المعاملة. راجع اتصال الخدمة قبل إعادة المحاولة. قد يكون الإرسال قد تم قبل انقطاع الرد.');
    }
    if(result.results) {
      document.getElementById('batch-result').textContent = 'تم توليد ' + result.count + ' معاملات تجريبية. الإيصال يعرض آخر معاملة.';
      renderReceipt(result.results[result.results.length - 1]);
    } else {
      document.getElementById('batch-result').textContent = '';
      renderReceipt(result);
    }
  } catch(error) {
    showError(error instanceof TypeError ? 'تعذر الاتصال بالخدمة. تأكد من تشغيل التطبيق، وراجع حالة الإرسال قبل المحاولة مجددًا.' : error.message);
  } finally {
    busy = false; document.querySelectorAll('button').forEach(button => button.disabled = false);
  }
}
form.addEventListener('submit', event => {
  event.preventDefault();
  if(!form.reportValidity()) return;
  const data = Object.fromEntries(new FormData(form));
  data.sender_name = data.sender_name.trim(); data.receiver_name = data.receiver_name.trim();
  if(data.sender_name.length < 2 || data.receiver_name.length < 2) { showError('اكتب اسم المرسل والمستلم بحرفين على الأقل.'); return; }
  if(!/[1-9]/.test(data.amount)) { showError('المبلغ لازم يكون أكبر من صفر.'); return; }
  for(const key of ['type_id','currency_id','status_id']) data[key] = Number(data[key]);
  data.bank_id = data.type_id === 2 ? null : Number(data.bank_id);
  data.wallet_id = data.type_id === 1 ? null : Number(data.wallet_id);
  data.transaction_id = 'TXN-' + crypto.randomUUID().replaceAll('-','').toUpperCase();
  data.reference_number = 'REF-' + crypto.randomUUID().replaceAll('-','').toUpperCase();
  data.transaction_timestamp = new Date().toISOString();
  send('/transactions',data);
});
document.getElementById('fill').addEventListener('click', () => {
  const sample = {sender_name:'أحمد علي',sender_phone:'00000000001',receiver_name:'منى حسن',receiver_phone:'00000000002',amount:'250.00',currency_id:'1',type_id:'1',bank_id:'1',wallet_id:'1',status_id:'1'};
  for(const [key,value] of Object.entries(sample)) form.elements[key].value = value;
  errorBox.hidden = true; updateRails();
});
document.getElementById('one').addEventListener('click', () => send('/transactions/generate'));
document.getElementById('ten').addEventListener('click', () => send('/transactions/generate-batch?count=10'));
