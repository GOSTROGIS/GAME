import assert from 'node:assert/strict';
import test from 'node:test';
import {createWhistle} from '../../site/fight/whistle.mjs';

function fixture(available=true){
  const world={phase:'ready',enemy:{version:1,clip:'Attack',age:0}};
  const button={hidden:false,setAttribute(k,v){this[k]=v;}};
  const log={opens:0,notes:[],stops:[]};
  const parameter={
    setValueAtTime(){},exponentialRampToValueAtTime(){},
    linearRampToValueAtTime(){},cancelScheduledValues(){}
  };
  class Context{
    constructor(){log.opens++;}
    state='running';
    currentTime=0;
    createGain(){return {gain:parameter,connect(){}};}
    createOscillator(){
      return {
        frequency:{...parameter,setValueAtTime:hz=>log.notes.push(hz)},
        connect(){},start(){},stop:when=>log.stops.push(when)
      };
    }
  }
  const cue=createWhistle(button,()=>world,available?Context:null);
  cue.select('kilnwhistle_runner');
  const frame=n=>{world.enemy.age=n/24;cue.update();};
  return {button,world,log,cue,frame};
}

test('Runner warning follows animation frames and cancels on pause, interruption or mute',()=>{
  const {button,world,log,cue,frame}=fixture();
  assert.equal(button['aria-pressed'],'false');
  button.onclick();
  assert.equal(log.opens,0);
  world.phase='playing';
  cue.start();
  assert.equal(log.opens,1);
  for(const [i,n] of [7,13,18,22].entries()){
    frame(n-1);
    assert.equal(log.notes.length,2*i);
    frame(n);frame(n);
    assert.equal(log.notes.length,2*(i+1));
    if(i)assert(log.notes[2*i]>log.notes[2*i-2]);
  }
  world.phase='paused';
  cue.stop();
  assert.deepEqual(log.stops.slice(-8),Array(8).fill(.015));
  world.phase='playing';
  cue.start();frame(23);frame(38);
  assert.equal(log.notes.length,8);
  world.enemy.version++;
  frame(7);
  assert.equal(log.notes.length,10);
  world.enemy.clip='Hit';
  frame(8);
  assert.equal(log.stops.at(-1),.015);
  world.enemy.clip='Attack';world.enemy.version++;
  frame(7);
  button.onclick();
  frame(13);
  assert.equal(log.notes.length,12);
  assert.equal(log.stops.at(-1),.015);
});

test('stored opt-in still requires play and a visible sound button',t=>{
  const prior=Object.getOwnPropertyDescriptor(globalThis,'localStorage');
  const prefs=new Map();
  t.after(()=>{
    if(prior)Object.defineProperty(globalThis,'localStorage',prior);
    else delete globalThis.localStorage;
  });
  Object.defineProperty(globalThis,'localStorage',{configurable:true,value:{
    getItem:k=>prefs.get(k),setItem:(k,v)=>prefs.set(k,v)
  }});
  fixture().button.onclick();
  const {button,world,log,cue,frame}=fixture();
  assert.equal(button['aria-pressed'],'true');
  assert.equal(log.opens,0);
  world.phase='playing';button.hidden=true;
  cue.start();frame(7);
  assert.equal(log.opens,0);
  button.hidden=false;
  cue.start();frame(13);
  assert.equal(log.notes.length,2);
  cue.stop();world.enemy.age=0;
  cue.start();frame(7);
  assert.equal(log.notes.length,4);
  assert.equal(log.opens,1);
  button.onclick();
  assert.equal(fixture().button['aria-pressed'],'false');
});

test('unsupported audio leaves the encounter silent',()=>{
  const {button,world,log,cue,frame}=fixture(false);
  assert(button.disabled);
  world.phase='playing';
  cue.start();frame(13);
  assert.equal(log.opens,0);
  assert.deepEqual(log.notes,[]);
});

test('Viper sounds a held G3 then D4, skipping elapsed notes after resume',()=>{
  const {button,world,log,cue,frame}=fixture();
  cue.select('organ_pipe_viper');
  assert.match(button['aria-label'],/Viper/);
  button.onclick();
  assert.equal(log.opens,0);
  world.phase='playing';
  cue.start();
  frame(6);
  assert.deepEqual(log.notes,[]);
  frame(7);frame(7);
  assert.deepEqual(log.notes,[196,392,588]);
  assert.deepEqual(log.stops,Array(3).fill(10/24+.01));
  world.phase='paused';cue.stop();
  world.phase='playing';cue.start();
  frame(19);
  assert.equal(log.notes.length,3);
  frame(20);frame(20);frame(34);
  assert.deepEqual(log.notes.slice(3),[1,2,3].map(n=>293.665*n));
  assert.deepEqual(log.stops.slice(-3),Array(3).fill(7/24+.01));
  cue.select('knucklelatch');
  assert(button.hidden);
  assert.deepEqual(log.stops.slice(-3),Array(3).fill(.015));
  world.enemy.version++;world.enemy.age=0;
  cue.start();frame(7);
  assert.equal(log.notes.length,6);
  cue.select('kilnwhistle_runner');
  assert(!button.hidden);
  assert.match(button['aria-label'],/Runner/);
  world.enemy.age=0;cue.start();frame(7);
  assert.equal(log.notes.length,8);
  assert.equal(log.opens,1);
});
