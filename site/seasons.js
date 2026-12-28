const seasons = [["All seasons", 1243, 825, 1234, 634, 672, 820, 446, 414, 188], ["2026", 74, 61, 73, 37, 45, 61, 35, 12, 2], ["2025", 74, 60, 71, 43, 37, 59, 34, 12, 9], ["2024", 71, 52, 71, 31, 36, 52, 24, 19, 7], ["2023", 74, 53, 73, 34, 33, 52, 23, 21, 11], ["2022", 74, 59, 74, 36, 37, 59, 29, 15, 7], ["2021", 60, 44, 60, 35, 37, 44, 28, 16, 7], ["2020", 60, 33, 60, 25, 30, 33, 14, 27, 11], ["2019", 60, 50, 59, 36, 36, 49, 31, 10, 5], ["2018", 60, 50, 60, 32, 32, 50, 27, 10, 5], ["2017", 59, 48, 59, 34, 33, 48, 28, 11, 6], ["2016", 60, 49, 60, 34, 41, 49, 32, 11, 2], ["2015", 59, 34, 57, 28, 25, 32, 14, 25, 14], ["2014", 60, 41, 60, 30, 37, 41, 24, 19, 6], ["2013", 76, 31, 76, 36, 39, 31, 15, 45, 21], ["2012", 74, 37, 74, 33, 40, 37, 18, 37, 15], ["2011", 73, 48, 72, 38, 40, 48, 27, 24, 11], ["2010", 60, 21, 60, 31, 28, 21, 10, 39, 21], ["2009", 57, 22, 57, 33, 30, 22, 14, 35, 19], ["2008", 58, 32, 58, 28, 36, 32, 19, 26, 9]];
const pick = document.querySelector('#season');
const results = document.querySelector('#rates');
seasons.forEach(([year],i) => pick.add(new Option(year,i)));
function update() {
  const [year,games,fields,n,toss,chase,f,fw,b,bw] = seasons[pick.value];
  const rows = [
    ['Won the toss',toss,n], ['Lost the toss',n-toss,n],
    ['Batted first',n-chase,n], ['Chased',chase,n],
    ['Chose to bat',bw,b], ['Chose to chase',fw,f],
    ['Sent in to bat',f-fw,f], ['Asked to chase',b-bw,b]
  ];
  results.innerHTML = rows.map(([title,w,g]) => {
    const p = (100*w/g).toFixed(1);
    return '<tr><td>'+title+'</td><td>'+w+' / '+g+'</td><td><b>'+p+'%</b></td></tr>';
  }).join('');
  document.querySelector('#sample').textContent = fields+' of '+games+' toss winners chose to field. '+(games-n)+' matches without a winner excluded from win rates.'+(Math.min(f,b)<20?' Small sample: fewer than 20 games for one choice.':'');
}
pick.addEventListener('change',update);
update();
