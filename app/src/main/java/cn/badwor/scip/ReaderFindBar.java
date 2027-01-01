package cn.badwor.scip;

import android.content.Context;
import android.graphics.Typeface;
import android.text.Editable;
import android.text.InputFilter;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.webkit.WebView;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

/** A temporary reader-only search panel. Search text never leaves the WebView. */
final class ReaderFindBar extends LinearLayout {
    private final WebView page;
    private final EditText query;
    private final TextView count;
    private final Button previous,next,close;
    private final Runnable search=this::searchNow;
    private String issued="";
    private boolean opened,indexing,initialJump;
    private int matches;

    ReaderFindBar(Context context,WebView page,Runnable onClose){
        super(context);this.page=page;
        setOrientation(VERTICAL);setPadding(dp(10),dp(4),dp(10),dp(5));setVisibility(GONE);
        LinearLayout top=new LinearLayout(context);top.setGravity(Gravity.CENTER_VERTICAL);addView(top,new LayoutParams(-1,-2));
        query=new EditText(context);query.setSingleLine(true);query.setTextSize(15);query.setHint("输入关键词");
        query.setContentDescription("页内查找关键词");query.setImeOptions(EditorInfo.IME_ACTION_SEARCH|EditorInfo.IME_FLAG_NO_EXTRACT_UI);
        query.setFilters(new InputFilter[]{new InputFilter.LengthFilter(120)});
        top.addView(query,new LayoutParams(0,dp(48),1));
        close=button("关闭","关闭页内查找",onClose);top.addView(close,new LayoutParams(dp(58),dp(48)));
        LinearLayout nav=new LinearLayout(context);nav.setGravity(Gravity.CENTER_VERTICAL);addView(nav,new LayoutParams(-1,-2));
        count=new TextView(context);count.setPadding(dp(4),0,0,0);count.setTypeface(Typeface.MONOSPACE);count.setTextSize(12);
        count.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);nav.addView(count,new LayoutParams(0,-2,1));
        previous=button("↑ 上一处","上一处匹配",()->move(false));next=button("↓ 下一处","下一处匹配",()->move(true));
        nav.addView(previous,new LayoutParams(dp(78),dp(44)));nav.addView(next,new LayoutParams(dp(78),dp(44)));
        query.addTextChangedListener(new TextWatcher(){
            @Override public void beforeTextChanged(CharSequence s,int start,int n,int after){}
            @Override public void onTextChanged(CharSequence s,int start,int before,int n){
                if(!opened)return;
                removeCallbacks(search);indexing=false;setMatches(0);issued="";page.clearMatches();
                if(term().isEmpty())count.setText("输入关键词以查找");
                else{count.setText("正在查找…");postDelayed(search,160);}
            }
            @Override public void afterTextChanged(Editable s){}
        });
        query.setOnEditorActionListener((text,action,event)->{
            if(action!=EditorInfo.IME_ACTION_SEARCH&&(event==null||event.getKeyCode()!=KeyEvent.KEYCODE_ENTER))return false;
            if(event!=null&&event.getAction()!=KeyEvent.ACTION_UP)return true;
            String textToFind=term();
            if(!textToFind.equals(issued))searchNow();else if(!indexing&&matches>0)page.findNext(true);
            hideKeyboard();return true;
        });
        paint();
    }
    void paint(){
        setBackground(ReaderMenu.shape(ReaderMenu.BG,0,dp(1)));
        query.setTextColor(ReaderMenu.INK);query.setHintTextColor(0xffa0b9ae);count.setTextColor(ReaderMenu.INK);
        for(Button b:new Button[]{previous,next,close})b.setTextColor(ReaderMenu.INK);
    }
    void open(){
        if(opened)return;
        opened=true;issued="";indexing=false;setMatches(0);count.setText("输入关键词以查找");setVisibility(VISIBLE);
        page.setFindListener(this::found);query.requestFocus();query.post(()->{
            if(opened&&query.hasFocus())keyboard().showSoftInput(query,InputMethodManager.SHOW_IMPLICIT);
        });
    }
    boolean isOpen(){return opened;}
    void dismiss(){
        if(!opened)return;
        opened=false;removeCallbacks(search);hideKeyboard();query.clearFocus();
        page.setFindListener(null);page.clearMatches();query.setText("");setVisibility(GONE);
    }
    private String term(){return query.getText().toString().trim();}
    private void searchNow(){
        removeCallbacks(search);String text=term();
        if(!opened||text.isEmpty())return;
        issued=text;indexing=true;initialJump=false;setMatches(0);count.setText("正在查找…");page.findAllAsync(text);
    }
    private void found(int ordinal,int total,boolean done){
        if(!opened||issued.isEmpty()||!issued.equals(term())||!done)return;
        indexing=false;setMatches(total);
        count.setText(total<=0?"无匹配":ordinal<0?"共 "+total+" 处":"第 "+(ordinal+1)+" / "+total+" 处");
        if(total>0&&ordinal<0&&!initialJump){initialJump=true;page.findNext(true);}
    }
    private void move(boolean forward){if(opened&&!indexing&&matches>0){hideKeyboard();page.findNext(forward);}}
    private void setMatches(int total){matches=total;previous.setEnabled(total>1);next.setEnabled(total>1);}
    private InputMethodManager keyboard(){return (InputMethodManager)getContext().getSystemService(Context.INPUT_METHOD_SERVICE);}
    private void hideKeyboard(){keyboard().hideSoftInputFromWindow(query.getWindowToken(),0);}
    private Button button(String label,String description,Runnable action){
        Button b=new Button(getContext(),null,android.R.attr.borderlessButtonStyle);b.setText(label);b.setTextSize(13);b.setAllCaps(false);
        b.setMinWidth(0);b.setMinimumWidth(0);b.setPadding(0,0,0,0);b.setContentDescription(description);b.setOnClickListener(v->action.run());return b;
    }
    private int dp(int x){return Math.round(x*getResources().getDisplayMetrics().density);}
}
