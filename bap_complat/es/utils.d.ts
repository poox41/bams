/**
 * @author Kuitos
 * @since 2019-05-15
 */
export declare function sleep(ms: number): Promise<unknown>;
export declare function isConstructable(fn: () => void | FunctionConstructor): number | boolean;
export declare function getDefaultTplWrapper(appName: string): (tpl: string) => string;
export declare function getWrapperId(appName: string): string;
