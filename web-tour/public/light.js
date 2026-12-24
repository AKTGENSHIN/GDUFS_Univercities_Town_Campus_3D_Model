import * as T from './vendor/three.module.min.js';

const atmosphere = /* glsl */ `
uniform vec3 sunDir;
const vec3 haze = vec3(.835,.913,.946);
vec3 mist(vec3 col,vec3 ray,float d){
  float f=1.-exp(-.000013*d*d);
  float glow=pow(max(0.,dot(ray,sunDir)),6.);
  return mix(col,haze+vec3(.12,.06,.018)*glow,smoothstep(0.,1.,f)*.98);
}
`;

export function makeSky(uniforms) {
  const mat=new T.ShaderMaterial({uniforms,side:T.BackSide,depthWrite:false,
    vertexShader:`
      varying vec3 ray;
      void main(){
        ray=position;
        gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);
        gl_Position.z=gl_Position.w;
      }`,
    fragmentShader:atmosphere+`
      varying vec3 ray;
      float hash(vec2 q){
        vec3 p=fract(q.xyx*vec3(.1031,.103,.0973));
        p+=dot(p,p.yzx+33.33);
        return fract((p.x+p.y)*p.z);
      }
      float noise(vec2 q){
        vec2 a=floor(q), f=fract(q); f=f*f*(3.-2.*f);
        return mix(mix(hash(a),hash(a+vec2(1,0)),f.x),
                   mix(hash(a+vec2(0,1)),hash(a+1.),f.x),f.y);
      }
      float fbm(vec2 p){
        float n=0., w=.55;
        for(int i=0;i<6;i++){n+=w*noise(p);p=mat2(1.61,1.2,-1.2,1.61)*p+17.3;w*=.48;}
        return n;
      }
      void main(){
        vec3 v=normalize(ray);
        float sun=max(0.,dot(v,sunDir));
        float h=clamp(v.y,0.,1.);
        vec3 c=mix(haze,vec3(.225,.57,.864),1.-exp(-h*4.3));
        c=mix(c,vec3(.085,.37,.72),h*.53);
        vec2 p=v.xz/(h+.075)*2.2;
        float n=fbm(p+vec2(45.3,5.));
        float cloud=smoothstep(.535,.78,n)*smoothstep(.015,.15,h);
        c=mix(c,mix(vec3(.81,.877,.94),vec3(1.,.99,.97),smoothstep(.53,.68,n)),cloud*.94);
        c+=vec3(1.,.83,.55)*(.22*pow(sun,8.)+.45*pow(sun,165.)+smoothstep(.99962,.99991,sun));
        gl_FragColor=vec4(c,1.);
      }`
  });
  const sky=new T.Mesh(new T.SphereGeometry(10,24,12),mat);
  sky.frustumCulled=false;
  sky.renderOrder=20;
  return sky;
}

const vertex=/* glsl */ `
  attribute vec4 paint;
  varying vec4 vPaint;
  varying vec3 w;
  varying vec2 vUV;
  void main(){
    vec4 world=vec4(position,1.);
    #ifdef USE_INSTANCING
      world=instanceMatrix*world;
    #endif
    w=world.xyz;vPaint=paint;vUV=uv;
    gl_Position=projectionMatrix*viewMatrix*world;
  }`;

const fragment=atmosphere+/* glsl */ `
  precision highp sampler2DArray;
  uniform sampler2DArray leaves;
  uniform sampler2DArray paving;
  uniform sampler2D shadeMap;
  uniform mat4 sunMatrix;
  uniform float texel;
  uniform bool depthPass;
  uniform vec2 slots[32];
  varying vec4 vPaint;
  varying vec3 w;
  varying vec2 vUV;
  float shadow(vec3 n,float nl){
    vec3 uvw=(sunMatrix*vec4(w+n*.036,1.)).xyz*.5+.5;
    float edge=max(abs(uvw.x-.5),abs(uvw.y-.5));
    if(edge>.499)return 1.;
    float bias=(.00022+.00059*(1.-nl))*(texel*2048.);
    float s=0.;
    for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
      float z=textureLod(shadeMap,uvw.xy+vec2(i,j)*texel,0.).r;
      s+=step(uvw.z-bias,z);
    }
    return mix(s/9.,1.,smoothstep(.40,.497,edge));
  }
  vec3 sampleAt(vec2 p,float id){return texture(paving,vec3(p,id)).rgb-.5;}
  void main(){
    int type=int(vPaint.a*255.+.5);
    vec3 c=vPaint.rgb*vPaint.rgb;
    bool leaf=type==8;
    if(type>=16){
      int layer=type-16;
      vec4 a=texture(leaves,vec3(vUV,float(layer)));
      if(slots[layer].x>.5 && a.a<.34)discard;
      c*=a.rgb*a.rgb;
      leaf=slots[layer].y>.5;
    }
    if(depthPass){gl_FragColor=vec4(1.);return;}
    vec3 view=cameraPosition-w;
    float d=length(view);
    vec3 V=view/d;
    vec3 N=normalize(cross(dFdx(w),dFdy(w)));
    if(dot(V,N)<0.)N=-N;
    vec3 absN=abs(N);
    vec2 q=absN.y>max(absN.x,absN.z)?w.xz:vec2(absN.x>absN.z?w.z:w.x,w.y);
    float nl=max(0.,dot(N,sunDir));
    float lit=shadow(N,nl);
    float edge=pow(clamp(1.-dot(V,N),0.,1.),4.);
    vec3 R=reflect(-V,N);
    vec3 env=mix(vec3(.14,.225,.235),vec3(.5,.76,1.),clamp(R.y*1.4+.36,0.,1.));
    vec3 light=mix(vec3(.205,.18,.16),vec3(.375,.44,.54),clamp(N.y*.62+.48,0.,1.));
    vec3 spec=vec3(0.);
    if(type==1){
      c*=1.+dot(sampleAt(q*.84,0.),vec3(.43,.38,.15));
    }else if(type==2){
      c*=.96+dot(sampleAt(q*.52,1.),vec3(.66,.45,.22));
      spec=env*.029*edge;
    }else if(type==3){
      c*=vec3(.85,1.,.90)*(1.+dot(sampleAt(q*.36,2.),vec3(.85,.51,.26))+sampleAt(q*.092,2.).g*.94);
    }else if(type==4){
      c*=.55+sampleAt(q*.15,3.).g*.3;
      spec=env*(.16+.4*edge)*(.6+.4*lit);
    }else if(type==5){
      vec3 a=sampleAt(q*.047,4.);
      c=vec3(.022,.136,.142);
      spec=mix(vec3(.014,.043,.058),env,.07+.48*edge)*(.79+.86*a.r+.76*a.b);
    }else if(type==6){
      c*=1.+dot(sampleAt(q*.71,5.),vec3(.75,.28,.33));
    }else if(type==7){
      spec=env*c*(.18+.4*edge)+pow(max(0.,dot(sunDir,R)),32.)*lit*.2;
    }else if(leaf){
      nl=.32+.63*abs(dot(N,sunDir));
      light=vec3(.35,.426,.37);
      spec=.082*c*pow(max(0.,dot(-sunDir,V)),3.);
    }
    vec3 color=c*(light+vec3(1.01,.925,.775)*nl*lit)+spec;
    vec3 hi=max(color-.68,vec3(0.));
    color=min(color,vec3(.68))+hi/(1.+hi*3.18);
    color=pow(max(vec3(.0001),color),vec3(.478));
    gl_FragColor=vec4(mist(color,-V,d),1.);
  }`;

export function lighting(textures,meta,mobile){
  const res=mobile?1024:2048;
  const target=new T.WebGLRenderTarget(res,res,{depthTexture:new T.DepthTexture(res,res)});
  target.depthTexture.type=T.UnsignedIntType;
  const slots=Array.from({length:32},(_,i)=>new T.Vector2(+!!meta.textures[i]?.clip,+!!meta.textures[i]?.leaf));
  const uniforms={
    sunDir:{value:new T.Vector3(.92,1.04,-.17).normalize()},
    leaves:{value:textures.leaves},paving:{value:textures.paving},
    slots:{value:slots},texel:{value:1/res},
    sunMatrix:{value:new T.Matrix4()},shadeMap:{value:null},depthPass:{value:false}
  };
  const cam=new T.OrthographicCamera(-72,72,72,-72,2,365);
  const surface=new T.ShaderMaterial({uniforms,vertexShader:vertex,fragmentShader:fragment,side:T.DoubleSide});
  const sky=makeSky(uniforms);
  function bake(renderer,scene,center){
    cam.position.copy(center).addScaledVector(uniforms.sunDir.value,175);
    cam.lookAt(center);
    cam.updateMatrixWorld();
    uniforms.sunMatrix.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
    uniforms.shadeMap.value=null;
    uniforms.depthPass.value=true;
    renderer.setRenderTarget(target);
    renderer.render(scene,cam);
    renderer.setRenderTarget(null);
    uniforms.depthPass.value=false;
    uniforms.shadeMap.value=target.depthTexture;
  }
  return {sky,surface,bake,uniforms};
}

export function makeDistantTrees(texture,uniforms){
  const mat=new T.ShaderMaterial({
    uniforms:{forest:{value:texture},sunDir:uniforms.sunDir},side:T.DoubleSide,
    vertexShader:`
      attribute vec4 rootScale;
      attribute vec2 cell;
      varying vec2 t;
      varying float dist;
      varying vec3 ray;
      void main(){
        vec3 w=rootScale.xyz;
        vec2 d=normalize(cameraPosition.xz-w.xz);
        w.xz+=vec2(d.y,-d.x)*position.x*rootScale.w;
        w.y+=position.y*cell.y;
        ray=w-cameraPosition;
        dist=length(ray);
        t=(vec2(mod(cell.x,4.),3.-floor(cell.x/4.))+uv)*.25;
        gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);
      }`,
    fragmentShader:atmosphere+`
      uniform sampler2D forest;
      varying vec2 t;
      varying float dist;
      varying vec3 ray;
      void main(){
        vec4 a=texture2D(forest,t);
        if(a.a<.32) discard;
        gl_FragColor=vec4(mist(a.rgb,normalize(ray),dist),1.);
      }`
  });
  const g=new T.InstancedBufferGeometry();
  const quad=new T.PlaneGeometry();
  g.setAttribute("position",quad.attributes.position);
  g.setAttribute("uv",quad.attributes.uv);
  g.setIndex(quad.index);
  g.setAttribute("rootScale",new T.InstancedBufferAttribute(new Float32Array(4*5500),4));
  g.setAttribute("cell",new T.InstancedBufferAttribute(new Float32Array(2*5500),2));
  const obj=new T.Mesh(g,mat);
  obj.frustumCulled=false;
  obj.renderOrder=3;
  g.instanceCount=0;
  return obj;
}
