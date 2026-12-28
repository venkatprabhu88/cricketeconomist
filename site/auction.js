// Winning bid and season budget, in USD millions (2008) or INR crore (2025).
const bids = [[1.5,5],[1.35,5],[27,120],[26.75,120],[23.75,120]];
const get = id => document.getElementById(id);
const money = n => '₹' + Number(n.toFixed(2)) + ' cr';
function showBid() {
  const index = get('player').value;
  const [bid, cap] = bids[index];
  const format = cap === 5 ? n => '$'+n+'m' : money;
  const name = get('player').selectedOptions[0].text.split(' · ')[0];
  const purse = Number(get('purse').value);
  const share = bid / cap;
  const percentage = Number((share * 100).toFixed(2)) + '%';
  const cost = share * purse;
  get('amount').textContent = money(purse);
  get('purse').setAttribute('aria-valuetext', purse + ' crore rupees');
  get('price').textContent = money(cost);
  get('share').textContent = percentage + ' of the purse';
  get('portion').style.width = percentage;
  get('explain').textContent = name + ': ' + format(bid) + ' ÷ ' + format(cap) + ' × ' + money(purse) + '. That leaves ' + money(purse-cost) + '.';
}
get('player').addEventListener('change', showBid);
get('purse').addEventListener('input', showBid);
showBid();
