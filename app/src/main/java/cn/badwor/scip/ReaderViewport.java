package cn.badwor.scip;

import android.content.Context;
import android.webkit.WebView;

/** Use the view's actual scroll range and extent in the same coordinate system. */
final class ReaderViewport extends WebView {
    ReaderViewport(Context context){super(context);}
    int scrollLimit(){return Math.max(0,computeVerticalScrollRange()-computeVerticalScrollExtent());}
    int readingProgress(){int max=scrollLimit();return max==0?0:(int)Math.round(10000d*Math.min(max,Math.max(0,getScrollY()))/max);}
    void restoreProgress(int progress){scrollTo(0,(int)Math.round((double)scrollLimit()*Math.min(10000,Math.max(0,progress))/10000d));}
}
