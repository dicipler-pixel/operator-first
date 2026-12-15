// Test the bundled numbers, optimal witnesses and interactive controls in a simulated document.
const fs = require("node:fs"), vm = require("node:vm"), assert = require("node:assert/strict");
function node() {
    return {
        value:"", children:[], style:{},
        get childElementCount(){return this.children.length},
        appendChild(c){this.children.push(c)},
        setAttribute(k,v){this[k]=v}
    };
}
const controls={};
const env=vm.createContext({document:{getElementById:id=>controls[id]??=node(),createElement:node}});
const script=fs.readFileSync("Pairs.html","utf8").split("<script>")[1].split("</script>")[0];
vm.runInContext(script, env, {timeout:5000});
const data=vm.runInContext("data",env);
const rows=fs.readFileSync("paired.csv","utf8").trim().split("\n").slice(1);
assert.equal(rows.length,594);
let tested=0;
for(const line of rows){
    const [basis,i,cross,fixed,swapped,either,K]=line.split(",");
    for(const k of [1,1000,3000,5000,6421,6422,+K]){
        for (const [mode,target] of Object.entries({fixed,swapped,either})){
            const {u,v,d,p,t,cross:c}=env.solve(data[basis][+i],k,mode);
            for(const [z,limits] of [[u,p],[v,t]]){
                assert.equal(z.reduce((a,b)=>a+b),k);
                assert.ok(z.every((x,j)=>Number.isInteger(x)&&x>=0&&x<=limits[j]));
            }
            assert.equal(u.reduce((sum,x,j)=>sum+Math.abs(x-v[j]),0),2*d);
            if(!c) assert.equal(u[0],v[0]);
            if(k===+K){assert.equal(d,+target);assert.equal(c,+cross)}
            tested++;
        }
    }
}
controls.reset.onclick();assert.match(controls.score.textContent,/433/);
controls.low.onclick();assert.match(controls.score.textContent,/^0 /);
controls.da.onclick();assert.match(controls.score.textContent,/4,117/);
for(let i=0;i<99;i++){controls.strip.children[i].onclick();assert.equal(+controls.pos.value,i)}
console.log(tested,"balanced displays, 594 source comparisons, 99 controls and three presets passed");
