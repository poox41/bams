/**
 * @author Kuitos
 * @since 2020-03-02
 */
import { LifeCycles } from '../register';
export default function getAddOns<T extends object>(global: Window, publicPath: string): LifeCycles<T>;
