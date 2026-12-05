import assert from "node:assert/strict";
import test from "node:test";
import {addCancelButton} from "../js/order-actions.js";
import {setupOrderQueue} from "../js/order-queue.js";
import {makeElement} from "./cart-fixtures.mjs";

function page() {
    const nodes = Object.fromEntries(["queue-message", "queue-orders", "queue-reload"].map(id => [id, makeElement()]));
    return {nodes, getElementById: id => nodes[id], createElement: makeElement};
}
const order = {order_id:"order-1",customer_id:"customer@example.com",restaurant_id:"rest-1",order_status:"placed",total_price:12,items:[{name:"Wrap",quantity:1}]};
const ok = value => ({ok:true,json:async()=>value});

test("customer cancel uses authenticated request and displays backend status",async()=>{
    const parent=makeElement(), message=makeElement(); let saved;
    const button=addCancelButton(page(),parent,order,async(path,options)=>{
        assert.equal(path,"/orders/order-1/cancel"); assert.equal(options.method,"POST");
        return ok({...order,order_status:"cancelled"});
    },data=>saved=data,message);
    await button.listeners.click();
    assert.equal(saved.order_status,"cancelled");assert.equal(button.hidden,true);
});

test("failed customer cancellation remains retryable and does not change displayed state",async()=>{
    const message=makeElement();let changed=false;
    const button=addCancelButton(page(),makeElement(),order,async()=>({ok:false,json:async()=>({detail:"Already accepted"})}),()=>changed=true,message);
    await button.listeners.click();assert.equal(changed,false);assert.equal(button.disabled,false);assert.equal(message.textContent,"Already accepted");
});

test("accepted and terminal customer orders have no cancel action",()=>{
    for(const status of ["accepted","confirmed","delivered","cancelled"])
        assert.equal(addCancelButton(page(),makeElement(),{...order,order_status:status},()=>{},()=>{},makeElement()),null);
});

test("manager queue advances only the next public state and reloads backend response",async()=>{
    const doc=page();let current=order;const requests=[];
    await setupOrderQueue(doc,async(path,options)=>{
        requests.push([path,options]);
        if(path==="/auth/me")return ok({role:"restaurant_manager",restaurant_id:"rest-1"});
        if(path==="/restaurants/rest-1/orders")return ok([current]);
        assert.equal(path,"/orders/order-1/status");assert.deepEqual(options,{method:"PATCH",body:{order_status:"accepted"}});
        current={...order,order_status:"accepted"};return ok(current);
    });
    let row=doc.nodes["queue-orders"].children[0];
    await row.children.find(el=>el.textContent==="Mark accepted").listeners.click();
    row=doc.nodes["queue-orders"].children[0];
    assert.match(row.children[0].textContent,/accepted/);
    assert.ok(row.children.some(el=>el.textContent==="Mark preparing"));
});

test("ready orders cannot be marked delivered by public queue",async()=>{
    const doc=page();await setupOrderQueue(doc,async path=>ok(path==="/auth/me"?{role:"admin"}:[{...order,order_status:"ready_for_pickup"}]));
    assert.equal(doc.nodes["queue-orders"].children[0].children.length,2);
});

test("wrong-role queue stops before reading orders",async()=>{
    const doc=page();const paths=[];await setupOrderQueue(doc,async path=>{paths.push(path);return ok({role:"customer"});});
    assert.deepEqual(paths,["/auth/me"]);assert.match(doc.nodes["queue-message"].textContent,/Manager or admin/);
});

test("failed manager status update keeps old queue and enables retry",async()=>{
    const doc=page();await setupOrderQueue(doc,async(path,options)=>{
        if(path==="/auth/me")return ok({role:"restaurant_manager",restaurant_id:"rest-1"});
        if(options)return {ok:false,json:async()=>({detail:"Cannot skip state"})};
        return ok([order]);
    });
    const row=doc.nodes["queue-orders"].children[0], button=row.children.find(x=>x.textContent==="Mark accepted");
    await button.listeners.click();assert.match(row.children[0].textContent,/placed/);
    assert.equal(button.disabled,false);assert.equal(doc.nodes["queue-message"].textContent,"Cannot skip state");
});
