const wicket = document.querySelector('#wicket');
function updateTrade() {
  const runs = Number(wicket.value);
  const net = 19 * runs - 95;
  document.querySelector('#worth').textContent = runs;
  wicket.setAttribute('aria-valuetext', runs + ' runs');
  document.querySelector('#trade').textContent = net === 0
    ? 'Break-even: 19 × 5 = 95 runs.'
    : 'At that price, the group on ' + (net > 0 ? '49' : '48') + ' comes out ahead by ' + Math.abs(net) + ' runs in total.';
}
wicket.addEventListener('input', updateTrade);
updateTrade();
