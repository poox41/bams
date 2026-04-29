/**
 * @author kuitos
 * @since 2019-05-16
 */
import { ImportEntryOpts } from 'import-html-entry-externals';
declare global {
    interface Window {
        __POWERED_BY_QIANKUN__?: boolean;
        __INJECTED_PUBLIC_PATH_BY_QIANKUN__?: string;
    }
}
export declare type render = (props: {
    appContent: string;
    loading: boolean;
}) => any;
export declare type Entry = string | {
    scripts?: string[];
    styles?: string[];
    html?: string;
};
export declare type RegistrableApp<T extends object = {}> = {
    name: string;
    entry: Entry;
    render: render;
    activeRule: (location: Location) => boolean;
    props?: T;
};
export declare type StartOpts = {
    prefetch?: boolean | 'all';
    jsSandbox?: boolean;
    singular?: boolean | ((app: RegistrableApp<any>) => Promise<boolean>);
} & ImportEntryOpts;
export declare type Rebuilder = () => void;
export declare type Freer = () => Rebuilder;
