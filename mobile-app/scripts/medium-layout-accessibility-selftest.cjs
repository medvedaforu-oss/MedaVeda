const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),ts=require('typescript');
const {load,jsx,nodes}=require('./ui-harness.cjs');
const theme={};for(const [file,key]of [['colors','COLORS'],['fonts','FONT'],['spacing','SPACING'],['radius','RADIUS'],['shadows','SHADOW']])Object.assign(theme,load('mobile-app/src/theme/'+file+'.ts',{'./typography':load('mobile-app/src/theme/typography.ts',{})}));
const luminance=hex=>{const c=hex.slice(1).match(/../g).map(v=>parseInt(v,16)/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);return .2126*c[0]+.7152*c[1]+.0722*c[2]};
const contrast=(a,b)=>(Math.max(luminance(a),luminance(b))+.05)/(Math.min(luminance(a),luminance(b))+.05);
function styles(file){const text=fs.readFileSync('mobile-app/src/'+file,'utf8'),ast=ts.createSourceFile(file,text,ts.ScriptTarget.Latest,true,ts.ScriptKind.TSX);let value;function walk(n){if(ts.isCallExpression(n)&&n.expression.getText(ast)==='StyleSheet.create')value=vm.runInNewContext('('+n.arguments[0].getText(ast)+')',theme);ts.forEachChild(n,walk)}walk(ast);return value}
let cases=0;
for(const [file,button,text]of [
 ['screens/auth/LoginScreen.tsx','button','buttonText'],['screens/auth/ForgotPasswordScreen.tsx','button','buttonText'],['screens/auth/ResetPasswordScreen.tsx','button','buttonText'],['screens/auth/RegisterScreen.tsx','button','buttonText'],
 ['screens/payment/PaymentSuccessScreen.tsx','primaryButton','primaryButtonText'],['screens/payment/PaymentFailedScreen.tsx','primaryButton','primaryButtonText'],['screens/quiz/QuizInfoScreen.tsx','start','startText'],['components/LoadError.tsx','button','label'],['components/ErrorBoundary.tsx','button','buttonText']]){
 const s=styles(file),ratio=contrast(s[button].backgroundColor,s[text].color);assert(ratio>=4.5,`${file} action contrast ${ratio.toFixed(2)}`);cases++;
}
for(const file of ['screens/payment/PlayOrderSummaryScreen.tsx','screens/payment/PaymentSuccessScreen.tsx','screens/payment/PaymentFailedScreen.tsx','screens/profile/EditProfileScreen.tsx'])assert(fs.readFileSync('mobile-app/src/'+file,'utf8').includes('<ScrollView'));
const mocks={react:{},'react/jsx-runtime':jsx,'react-native':{View:'View',Text:'Text',TouchableOpacity:'Button',StyleSheet:{create:x=>x}},'../config/paymentProvider':{paymentProvider:'play'}};
for(const [file,key]of [['colors','COLORS'],['fonts','FONT'],['spacing','SPACING'],['radius','RADIUS'],['shadows','SHADOW']])mocks['../theme/'+file]={[key]:theme[key]};
for(const width of [320,360])for(const fontScale of [1,1.5,2]){
 const Card=load('mobile-app/src/components/ProductPosterCard.tsx',{...mocks,'react-native':{...mocks['react-native'],useWindowDimensions:()=>({width,height:640,fontScale})}}).default;
 const tree=Card({title:'Long MedVeda study package title',owned:true,price:49,onPress(){}}),cardStyle=Object.assign({},...tree.props.style);assert(cardStyle.width<=width-48);assert(cardStyle.width>=140*fontScale-8);const text=nodes(tree).filter(n=>n.type==='Text');assert(text.every(n=>n.props.numberOfLines===undefined));cases++;
}
console.log(`PASS ${cases} action-contrast and 320/360dp × 100/150/200% font layout contracts; scrollable recovery screens present. No native layout or device rendering claimed.`);
